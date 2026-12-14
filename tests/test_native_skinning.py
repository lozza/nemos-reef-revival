"""Compare the compiled animation kernel with the established palette path."""
import ctypes as C
from pathlib import Path
import random
import struct
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'desktop'))
from palette_skinning import IDENTITY, Palette


def rows(values, kind='f'):
    return [struct.pack('<' + kind * len(value), *value) for value in values]


class NativeSkinningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        name = 'nemo_bridge.dll' if sys.platform == 'win32' else 'libnemo_bridge.so'
        paths = [ROOT / 'desktop/native' / name, ROOT / 'desktop/linux/lib' / name]
        path = next((p for p in paths if p.exists()), None)
        if path is None:
            raise unittest.SkipTest('Build the native bridge to check compiled skinning')
        cls.library = C.CDLL(str(path))
        if not hasattr(cls.library, 'nemo_skin_positions'):
            raise RuntimeError('Rebuild the native bridge: skinning export is missing')

    def palette(self):
        palette = Palette()
        palette.enable_native(self.library)
        return palette

    def packed(self, palette, vertices, indices, weights):
        return palette.packed_positions(len(vertices), (len(vertices[0]), 0x1406, rows(vertices)),
                                        (len(indices[0]), 0x1401, rows(indices, 'B')),
                                        (len(weights[0]), 0x1406, rows(weights)))

    def test_randomized_shapes_and_non_normalized_weights_match_reference(self):
        rng = random.Random(90571)
        palette = self.palette()
        for index in range(32):
            palette.select(index)
            palette.load([rng.uniform(-20, 20) for _ in range(16)])
        for dimensions in (2, 3, 4):
            for units in (1, 2, 3):
                with self.subTest(dimensions=dimensions, units=units):
                    # Decode packed input first: both paths receive identical float32s.
                    vertices = [struct.unpack('<'+'f'*dimensions, value) for value in
                                rows([[rng.uniform(-100, 100) for _ in range(dimensions)] for _ in range(96)])]
                    indices = [[rng.randrange(32) for _ in range(units)] for _ in vertices]
                    weights = [struct.unpack('<'+'f'*units, value) for value in
                               rows([[rng.uniform(-1, 2) for _ in range(units)] for _ in vertices])]
                    vertices[-1], indices[-1], weights[-1] = vertices[0], indices[0], weights[0]
                    weights[1] = [0.0] * units
                    actual = self.packed(palette, vertices, indices, weights)
                    self.assertIsNotNone(actual)
                    expected = rows([palette.transform(v, i, w)[0] for v, i, w in zip(vertices, indices, weights)])
                    self.assertEqual(bytes(actual), b''.join(expected))

    def test_matrix_updates_are_seen_on_next_draw(self):
        palette = self.palette()
        args = ([[1, 2, 3]], [[31]], [[1]])
        self.assertEqual(list(self.packed(palette, *args)), [1, 2, 3, 1])
        palette.select(31)
        matrix = list(IDENTITY)
        matrix[12:15] = [5, 10, 15]
        palette.load(matrix)
        self.assertEqual(list(self.packed(palette, *args)), [6, 12, 18, 1])

    def test_rejects_bad_indices_nonfinite_and_overflow_for_reference_fallback(self):
        palette = self.palette()
        for vertices, indices, weights in (([[1, 2]], [[32]], [[1]]),
                                           ([[float('nan'), 2]], [[0]], [[1]]),
                                           ([[1, 2]], [[0]], [[float('inf')]])):
            self.assertIsNone(self.packed(palette, vertices, indices, weights))
        palette.select(0)
        palette.load([float('nan')] + list(IDENTITY[1:]))
        self.assertIsNone(self.packed(palette, [[1, 2]], [[0]], [[1]]))
        palette.load([3e38] * 16)
        self.assertIsNone(self.packed(palette, [[3e38, 2]], [[0]], [[1]]))

    def test_unsupported_formats_and_lengths_fall_back(self):
        palette = self.palette()
        positions = (2, 0x1406, rows([[1, 2]]))
        indices = (1, 0x1401, rows([[0]], 'B'))
        weights = (1, 0x1406, rows([[1]]))
        self.assertIsNone(palette.packed_positions(1, (2, 0x140c, positions[2]), indices, weights))
        self.assertIsNone(palette.packed_positions(2, positions, indices, weights))
        self.assertIsNone(palette.packed_positions(1, positions, indices, (2, 0x1406, rows([[1, 0]]))))
        self.assertIsNone(palette.packed_positions(1, (2, 0x1406, [b'bad']), indices, weights))
        palette.enable_native(SimpleNamespace())
        self.assertIsNone(palette.packed_positions(1, positions, indices, weights))

    def test_graphics_draw_uses_packed_buffer_and_retains_normal_fallback(self):
        from graphics_platform import GraphicsPlatform
        for with_normals in (False, True):
            with self.subTest(normals=with_normals):
                runtime = GraphicsPlatform.__new__(GraphicsPlatform)
                runtime.palette = self.palette()
                runtime.palette.enabled = True
                runtime.client_texture = 0x84c0
                runtime.host_matrix_mode = 0x1700
                runtime.direct_vertices = runtime.direct_vbos = False
                runtime.reuse_palette_vertices = True
                runtime.reuse_vbo_snapshots = True
                runtime.palette_vertices_transformed = runtime.palette_vertices_reused = runtime.draws = 0
                runtime.buffer_bindings = {0x8892: 0}
                runtime.attributes = {(0x8074, 0): (3, 0x1406, 0, 1, 0),
                                      (0x8844, 0): (1, 0x1401, 0, 2, 0),
                                      (0x86ad, 0): (1, 0x1406, 0, 3, 0)}
                buffers = {1: rows([[1, 2, 3], [4, 5, 6]]),
                           2: rows([[0], [0]], 'B'), 3: rows([[1], [1]])}
                if with_normals:
                    runtime.attributes[0x8075, 0] = (3, 0x1406, 0, 4, 0)
                    buffers[4] = rows([[0, 1, 0], [0, 1, 0]])
                runtime.enabled_attributes = set(runtime.attributes)
                runtime.vertex_reader = SimpleNamespace(read=lambda ids, pointer, *args: buffers[pointer])
                calls = []
                def checked(name, result, types, args):
                    if name == 'glGetFloatv':
                        args[1][:] = IDENTITY
                    if name == 'glVertexPointer':
                        calls.append(('vertices', C.string_at(args[3], 2 * 4 * 4)))
                    if name == 'glDrawArrays':
                        calls.append(('draw', args))
                runtime.graphics = SimpleNamespace(checked=checked)
                runtime.draw(4, [0, 1])
                self.assertIn(('vertices', b''.join(rows([[1, 2, 3, 1], [4, 5, 6, 1]]))), calls)
                self.assertIn(('draw', (4, 0, 2)), calls)
                self.assertEqual(runtime.palette.native_batches, int(not with_normals))
                self.assertEqual(runtime.palette_vertices_transformed, 2)


if __name__ == '__main__':
    unittest.main()

"""CPU implementation of the OES matrix-palette vertex transformation.

Matrices use OpenGL column-major storage. Positions become eye coordinates;
normals use the weighted inverse-transpose option permitted by the extension.
https://registry.khronos.org/OpenGL/extensions/OES/OES_matrix_palette.txt
"""
import ctypes as C

IDENTITY = tuple(float(i % 5 == 0) for i in range(16))


def position(matrix, value):
    value = tuple(value) + (0.0,) * max(0, 3 - len(value))
    value = value + (1.0,) if len(value) == 3 else value
    x, y, z, w = value[:4]
    # Keep Python's sum semantics (including compensated float sums on newer
    # Python), while avoiding twenty generator resumptions per vertex.
    return (sum((matrix[0]*x, matrix[4]*y, matrix[8]*z, matrix[12]*w)),
            sum((matrix[1]*x, matrix[5]*y, matrix[9]*z, matrix[13]*w)),
            sum((matrix[2]*x, matrix[6]*y, matrix[10]*z, matrix[14]*w)),
            sum((matrix[3]*x, matrix[7]*y, matrix[11]*z, matrix[15]*w)))


def normal(matrix, value):
    a, b, c = matrix[0], matrix[4], matrix[8]
    d, e, f = matrix[1], matrix[5], matrix[9]
    g, h, i = matrix[2], matrix[6], matrix[10]
    cofactors = ((e*i-f*h, f*g-d*i, d*h-e*g),
                 (c*h-b*i, a*i-c*g, b*g-a*h),
                 (b*f-c*e, c*d-a*f, a*e-b*d))
    determinant = a * cofactors[0][0] + b * cofactors[0][1] + c * cofactors[0][2]
    if abs(determinant) < 1e-20:
        raise ValueError("singular matrix in palette normal transformation")
    return tuple(sum(row[j] * value[j] for j in range(3)) / determinant for row in cofactors)


class Palette:
    capacity = 32
    vertex_units = 3

    def __init__(self):
        self.matrices = [IDENTITY for _ in range(self.capacity)]
        self.current = 0
        self.enabled = False
        self.matrix_mode = 0x1700
        self.last_transform_count = 0
        self.native_transform = None
        self.native_batches = self.native_vertices = 0
        self.native_matrices = (C.c_double * (self.capacity * 16))(*(IDENTITY * self.capacity))

    def select(self, index):
        if not 0 <= index < self.capacity:
            raise ValueError(f"palette matrix index out of range: {index}")
        self.current = index

    def load(self, matrix):
        if len(matrix) != 16:
            raise ValueError("palette matrix must contain 16 floats")
        self.matrices[self.current] = tuple(matrix)
        for i, value in enumerate(matrix):
            self.native_matrices[self.current * 16 + i] = value

    def enable_native(self, library):
        function = getattr(library, 'nemo_skin_positions', None)
        self.native_transform = None
        if function is not None:
            function.argtypes = [C.c_uint32]*3 + [C.c_void_p]*5
            function.restype = C.c_int
            self.native_transform = function

    def packed_positions(self, vertex_count, positions, indices, weights):
        """Return a retained float buffer, or None for the reference path."""
        if self.native_transform is None or not vertex_count:
            return None
        dimensions, kind, vertices = positions
        units, index_kind, index_rows = indices
        weight_units, weight_kind, weight_rows = weights
        if (kind != 0x1406 or index_kind != 0x1401 or weight_kind != 0x1406
                or not 2 <= dimensions <= 4 or not 1 <= units <= self.vertex_units
                or units != weight_units or not 0 < vertex_count <= 1_000_000):
            return None
        rows = (vertices,index_rows,weight_rows)
        sizes = (dimensions*4,units,units*4)
        if any(len(group)!=vertex_count or any(len(row)!=size for row in group)
               for group,size in zip(rows,sizes)):
            return None
        buffers = [b''.join(group) for group in rows]
        output = (C.c_float * (vertex_count*4))()
        if not self.native_transform(vertex_count,dimensions,units,self.native_matrices,*buffers,output):
            return None
        self.last_transform_count = vertex_count
        self.native_batches += 1
        self.native_vertices += vertex_count
        return output

    def transform(self, vertex, indices, weights, vertex_normal=None):
        if not 1 <= len(indices) <= self.vertex_units or len(indices) != len(weights):
            raise ValueError("invalid matrix-palette vertex units")
        transformed = [0.0] * 4
        transformed_normal = [0.0] * 3 if vertex_normal is not None else None
        for index, weight in zip(indices, weights):
            if not 0 <= index < self.capacity:
                raise ValueError(f"vertex references invalid palette matrix: {index}")
            matrix = self.matrices[index]
            p = position(matrix, vertex)
            transformed[0] += weight * p[0]
            transformed[1] += weight * p[1]
            transformed[2] += weight * p[2]
            transformed[3] += weight * p[3]
            if transformed_normal is not None:
                for j, value in enumerate(normal(matrix, vertex_normal)):
                    transformed_normal[j] += weight * value
        return transformed, transformed_normal

    def transform_indexed(self, vertex_ids, vertices, indices, weights, normals=None, reuse=True):
        """Reuse identical indexed vertices only within this draw's stable arrays."""
        cache = {}
        result = []
        self.last_transform_count = 0
        for offset, vertex_id in enumerate(vertex_ids):
            if not reuse or vertex_id not in cache:
                value = self.transform(vertices[offset], indices[offset], weights[offset],
                                       normals[offset] if normals is not None else None)
                self.last_transform_count += 1
                if reuse:
                    cache[vertex_id] = value
            else:
                value = cache[vertex_id]
            result.append(value)
        return result

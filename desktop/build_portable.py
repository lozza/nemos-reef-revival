"""Build a new self-contained Windows folder without replacing prior builds/saves."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD_DEPS = Path(os.environ.get('NEMO_BUILD_DEPS', HERE / '.build-deps'))
RUNTIME_DEPS = Path(os.environ.get('NEMO_RUNTIME_DEPS', HERE / '.deps'))
BUILD_RESOURCES = Path(os.environ.get('NEMO_BUILD_RESOURCES', HERE / 'work'))
sys.path[:0] = [str(BUILD_DEPS), str(RUNTIME_DEPS), str(ROOT / 'server')]
os.environ['PYINSTALLER_CONFIG_DIR'] = str(HERE / 'work/pyinstaller-cache')
from PyInstaller.__main__ import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime-only', action='store_true', help='Exclude the private APK and soundtrack')
    args = parser.parse_args()
    native = HERE/'native/nemo_bridge.dll'
    native_manifest = json.loads((HERE/'native/build-info.json').read_text(encoding='utf-8'))
    for name,digest in native_manifest['sources'].items():
        if hashlib.sha256((HERE/'native'/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Native sources changed: run desktop/build_native_bridge.py first')
    if hashlib.sha256(native.read_bytes()).hexdigest()!=native_manifest['dll_sha256']:
        raise RuntimeError('Native bridge binary differs from its build manifest')
    jit_folder = HERE/'work/jit-runtime'
    jit_manifests = []
    for name in ('core-build-info.json','dispatch-build-info.json'):
        manifest = json.loads((jit_folder/name).read_text(encoding='utf-8'))
        for path,digest in manifest['inputs'].items():
            if hashlib.sha256((HERE/path).read_bytes()).hexdigest()!=digest:
                raise RuntimeError('JIT sources changed; rebuild the JIT DLLs first')
        if hashlib.sha256((jit_folder/manifest['dll']).read_bytes()).hexdigest()!=manifest['dll_sha256']:
            raise RuntimeError('JIT DLL differs from its build manifest')
        jit_manifests.append(manifest)
    output = HERE / 'dist' / time.strftime('%Y%m%d-%H%M%S')
    for path in (output, HERE / 'work/portable-build', HERE / 'work/pyinstaller-cache'):
        if not path.resolve().is_relative_to(ROOT.resolve()):
            raise RuntimeError('Build directories must stay inside the project')
    output.mkdir(parents=True, exist_ok=False)
    build = HERE / 'work/portable-build' / output.name
    options = ['--onedir', '--windowed', '--name', 'NemosReef', '--noconfirm',
               '--distpath', str(output), '--workpath', str(build / 'work'), '--specpath', str(build),
               '--paths', str(HERE), '--paths', str(RUNTIME_DEPS), '--paths', str(ROOT / 'server'),
               '--add-data', f'{HERE / "matrix_shim.bin"}:.', '--log-level', 'WARN']
    options += ['--add-binary',f'{native}:native']
    for manifest in jit_manifests:
        options += ['--add-binary',f'{jit_folder/manifest["dll"]}:native']
    for package in ('unicorn', 'glfw', 'texture2ddecoder'):
        options += ['--collect-all', package]
    for resource in (ROOT / 'server').glob('*.json'):
        options += ['--add-data', f'{resource}:.']
    options += [str(HERE / 'portable.py')]
    run(options)
    bundle = output / 'NemosReef'
    from build_gameplay_manifest import write_build_manifest
    gameplay_manifest = write_build_manifest(bundle, ROOT)
    from portable_compatibility import configure_unicorn_launcher
    launcher_compatibility = configure_unicorn_launcher(bundle / 'NemosReef.exe')
    if not args.runtime_only:
        shutil.copy2(ROOT / 'nemo.apk', bundle / 'nemo.apk')
    music = bundle / 'music'
    music.mkdir()
    # Private local builds retain the user's restored original soundtrack.
    # Runtime-only public builds still work without these optional local files.
    music_tracks = []
    for number in range(4):
        track = None if args.runtime_only else next((ROOT/'music'/f'music{number}.{ext}' for ext in ('ogg','mp3')
                      if (ROOT/'music'/f'music{number}.{ext}').is_file()), None)
        if track is not None:
            shutil.copy2(track, music/track.name)
            music_tracks.append({'name':track.name,'sha256':hashlib.sha256(track.read_bytes()).hexdigest()})
    notices = bundle/'licenses'
    notices.mkdir()
    license_paths = {
        'Dynarmic.txt': BUILD_RESOURCES/'dynarmic-src/LICENSE.txt',
        'mcl.txt': BUILD_RESOURCES/'dynarmic-src/externals/mcl/LICENSE',
        'fmt.txt': BUILD_RESOURCES/'dynarmic-src/externals/fmt/LICENSE.rst',
        'robin-map.txt': BUILD_RESOURCES/'dynarmic-src/externals/robin-map/LICENSE',
        'Zydis.txt': BUILD_RESOURCES/'dynarmic-src/externals/zydis/LICENSE',
        'Zycore.txt': BUILD_RESOURCES/'dynarmic-src/externals/zycore/LICENSE',
        'Boost.txt': BUILD_RESOURCES/'dynarmic-deps/boost_1_86_0/LICENSE_1_0.txt',
        'Xbyak.txt': BUILD_RESOURCES/'dynarmic-src/externals/xbyak/COPYRIGHT'}
    for name,path in license_paths.items():
        shutil.copy2(path,notices/name)
    (music / 'READ ME.txt').write_text(
        "Put your original soundtrack here: music0.mp3, music1.mp3, music2.mp3, music3.mp3.\n"
        "Real .ogg files with the same names also work and take priority over MP3.\n"
        "Restart the game after adding or replacing tracks. Missing music stays silent.\n"
        "Use your own original tracks. Keep this folder beside NemosReef.exe.\n",
        encoding='utf-8')
    (bundle / 'START HERE.txt').write_text(
        "Double-click NemosReef.exe to play. Keep this whole folder together.\n\n"
        "Press F11 or Alt+Enter to toggle fullscreen. Escape returns to the window.\n\n"
        "Use the mouse wheel to zoom the reef in or out.\n\n"
        "This is an early desktop prototype of the original game. Initial loading\n"
        "can take several minutes and frame rate is still low. No Android or separate\n"
        "Python installation is required.\n\n"
        "For background music, put music0.mp3 through music3.mp3 in the music folder\n"
        "beside NemosReef.exe, then restart the game. Real .ogg tracks also work.\n"
        "The game controls playback; missing tracks stay silent. Use your own tracks.\n\n"
        "Your desktop saves are stored under %LOCALAPPDATA%\\NemosReef\\work\\play.\n"
        "The original nemo.apk beside the program is read without modification.\n",
        encoding='utf-8')
    manifest = {'executable': str(bundle / 'NemosReef.exe'), 'python': sys.version,
                'music': music_tracks,
                'gameplay': gameplay_manifest,
                'compiled_bridge':native_manifest, 'cpu_backend':'dynarmic', 'jit':jit_manifests,'native_strings':True,
                'launcher_compatibility': launcher_compatibility,
                'apk_sha256': (hashlib.sha256((bundle / 'nemo.apk').read_bytes()).hexdigest()
                               if not args.runtime_only else None),
                'build_packages': {d.metadata['Name']: d.version for d in
                                   importlib.metadata.distributions(path=[str(BUILD_DEPS)])}}
    (output / 'build-info.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    (HERE / 'work/latest-portable-build.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == '__main__':
    main()

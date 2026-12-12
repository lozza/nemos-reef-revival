"""Make a public Windows runtime from a verified private build, without game files."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

GAME_FILES = {'.apk', '.ogg', '.mp3', '.db', '.sqlite', '.sqlite3', '.log'}
PRIVATE_PARTS = {'client-data', 'server-data', 'work', '.cache', '__pycache__'}


def package(source, output, version, source_ref):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError('Release staging and the private build must be separate folders.')
    manifest = json.loads((source / 'gameplay-build-info.json').read_text())
    bundle = output / 'NemosReef'
    if bundle.exists():
        raise FileExistsError('Use a new staging folder for each release.')
    output.mkdir(parents=True, exist_ok=True)
    for path in source.rglob('*'):
        relative = path.relative_to(source)
        if not path.is_file() or path.suffix.lower() in GAME_FILES or PRIVATE_PARTS.intersection(relative.parts):
            continue
        if relative.parts[0] == 'music':
            continue
        destination = bundle / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    if (bundle / 'NemosReef.exe').read_bytes() != (source / 'NemosReef.exe').read_bytes():
        raise ValueError('The tested executable must be preserved exactly.')
    (bundle / 'music').mkdir()
    (bundle / 'START HERE.txt').write_text(
        "NEMO'S REEF REVIVAL - WINDOWS BETA\n\n"
        "1. Extract the whole ZIP.\n"
        "2. Put your original Android 1.8.1 APK beside NemosReef.exe. Name it nemo.apk.\n"
        "3. Open NemosReef.exe. The first load can take several minutes.\n\n"
        "Mouse: click or drag. Wheel: zoom. F11: fullscreen.\n"
        "No Android device, Docker or Python setup needed.\n\n"
        "Your reef saves automatically. Close the old game before updating.\n"
        "Known issues: slow loading; Nursery may distort (press Back);\n"
        "some quest counters need a game restart.\n\n"
        "Help: https://github.com/lozza/nemos-reef-revival/blob/main/DESKTOP.md\n",
        encoding='utf-8')
    (bundle / 'music' / 'READ ME.txt').write_text(
        'Optional: add your own music0.mp3, music1.mp3, music2.mp3 and music3.mp3 here.\n'
        'Matching .ogg files also work. Restart the game after adding them.\n', encoding='utf-8')
    info = {'version': version, 'platform': 'Windows x64', 'source_ref': source_ref,
            'backend_baseline_commit': manifest['backend_baseline_commit'],
            'original_game_files_included': False,
            'executable_sha256': hashlib.sha256((bundle / 'NemosReef.exe').read_bytes()).hexdigest()}
    (bundle / 'release-info.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
    from desktop_updates import write_update_info
    tag = version if version.startswith('windows-') else 'windows-' + version
    write_update_info(bundle, 'windows-x64', tag, source_ref)
    return bundle


def archive(bundle, destination):
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zip_file:
        for path in sorted(bundle.rglob('*')):
            if path.is_file():
                relative = path.relative_to(bundle)
                if path.suffix.lower() in GAME_FILES or PRIVATE_PARTS.intersection(relative.parts):
                    raise ValueError(f'Private or original game file in release: {relative}')
                zip_file.write(path, Path('NemosReef') / relative)
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix('.zip.sha256').write_text(f'{digest}  {destination.name}\n', encoding='ascii')
    return digest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--version', required=True)
    parser.add_argument('--source-ref', required=True)
    args = parser.parse_args()
    bundle = package(args.source, args.output, args.version, args.source_ref)
    destination = args.output / 'NemosReef-Windows-x64.zip'
    print(json.dumps({'bundle': str(bundle), 'archive': str(destination),
                      'sha256': archive(bundle, destination), 'game_files_included': False}))

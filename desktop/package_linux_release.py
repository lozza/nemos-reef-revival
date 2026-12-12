"""Stamp and package an asset-free Linux runtime for desktop auto-updates."""
import argparse
import hashlib
from pathlib import Path
import tarfile

from desktop_updates import PRIVATE_DIRECTORIES, PRIVATE_SUFFIXES, write_update_info


def package(bundle, output, tag, source_ref=''):
    bundle, output = Path(bundle).resolve(), Path(output).resolve()
    if bundle.name != 'NemosReef' or not (bundle / 'NemosReef').is_file():
        raise ValueError('Expected a built Linux NemosReef runtime folder')
    if output.is_relative_to(bundle):
        raise ValueError('Write the release archive outside its runtime')
    for path in bundle.rglob('*'):
        relative = path.relative_to(bundle)
        if path.suffix.lower() in PRIVATE_SUFFIXES or PRIVATE_DIRECTORIES.intersection(relative.parts):
            raise ValueError(f'Private/game file in public runtime: {relative}')
        if path.is_symlink() and not path.resolve().is_relative_to(bundle):
            raise ValueError(f'Runtime link escapes its folder: {relative}')
    write_update_info(bundle, 'linux-x86_64', tag, source_ref)
    with tarfile.open(output, 'x:gz', dereference=False) as archive:
        archive.add(bundle, arcname='NemosReef')
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_name(output.name + '.sha256').write_text(f'{digest}  {output.name}\n', encoding='ascii')
    return digest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--tag', required=True)
    parser.add_argument('--source-ref', default='')
    args = parser.parse_args()
    print(package(args.bundle, args.output, args.tag, args.source_ref))

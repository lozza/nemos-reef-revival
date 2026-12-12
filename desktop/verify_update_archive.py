"""Verify an asset-free release through the updater's actual extraction path."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from desktop_updates import EXECUTABLES, extract_runtime, read_info


def verify(archive, platform_name, work):
    work = Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='update-roundtrip-', dir=work) as temporary:
        temporary = Path(temporary).resolve()
        assert temporary.parent == work
        bundle = extract_runtime(archive, temporary / 'runtime', platform_name)
        info = read_info(bundle)
        if info['platform'] != platform_name:
            raise ValueError('Update archive platform mismatch')
        env = os.environ.copy()
        env['NEMO_DESKTOP_HOME'] = str(temporary / 'private-self-test')
        env['NEMO_DISABLE_UPDATES'] = '1'
        env.pop('NEMO_ASSET_HOME', None)
        subprocess.run([str(bundle / EXECUTABLES[platform_name]), '--self-test'],
                       env=env, cwd=bundle, check=True, timeout=120)
        print(f'Update archive verified: {info["tag"]} ({platform_name}); no game assets used.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--platform', required=True, choices=EXECUTABLES)
    parser.add_argument('--work', required=True, type=Path)
    args = parser.parse_args()
    verify(args.archive, args.platform, args.work)

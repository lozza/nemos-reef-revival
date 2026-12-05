"""Build the compatibility bridge with the already-installed x64 MSVC tools."""
import os
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def compiler_environment():
    setup = Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
    result = subprocess.run(f'cmd.exe /d /s /c "call "{setup}" >nul && set"',
                            capture_output=True, text=True, check=True)
    environment = dict(os.environ)
    environment.update(line.split('=',1) for line in result.stdout.splitlines() if '=' in line and not line.startswith('='))
    compiler = Path(environment['VCToolsInstallDir']) / 'bin/Hostx64/x64/cl.exe'
    return compiler,environment


def main():
    source = HERE / 'native'
    output = HERE / 'work/native-build'
    output.mkdir(parents=True, exist_ok=True)
    if os.name != 'nt':
        subprocess.run(['cc', '-O2', '-fPIC', '-shared', str(source / 'native_bridge.c'),
                        str(source / 'native_memory.c'),str(source / 'native_math.c'), str(source / 'native_draw.c'),
                        '-o', str(source / 'libnemo_bridge.so')], check=True)
        return
    compiler,environment = compiler_environment()
    subprocess.run([str(compiler), '/nologo', '/O2', '/MT', '/LD', '/W4',
                    str(source / 'native_bridge.c'), str(source / 'native_memory.c'),str(source / 'native_math.c'), str(source / 'native_draw.c'),
                    '/Fe:' + str(source / 'nemo_bridge.dll'),
                    '/link', '/IMPLIB:' + str(output / 'nemo_bridge.lib')],
                   env=environment, cwd=output, check=True)
    inputs = ['bridge_api.h','native_bridge.c','native_memory.c','native_math.c','native_draw.c','native_draw.h']
    manifest = {'compiler':str(compiler),'architecture':'x64','optimization':'O2, static CRT',
                'sources':{name:hashlib.sha256((source/name).read_bytes()).hexdigest() for name in inputs},
                'dll_sha256':hashlib.sha256((source/'nemo_bridge.dll').read_bytes()).hexdigest()}
    (source/'build-info.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(source / 'nemo_bridge.dll', flush=True)


if __name__ == '__main__':
    main()

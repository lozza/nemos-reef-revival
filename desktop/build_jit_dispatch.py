"""Build only the isolated, experimental JIT callback dispatcher."""
from pathlib import Path
import hashlib
import json
import subprocess
from build_native_bridge import compiler_environment

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    compiler, environment = compiler_environment()
    folder = HERE/'work/jit-runtime'
    subprocess.run([str(compiler), '/nologo', '/O2', '/MT', '/LD', '/W4',
                    str(folder/'jit_dispatch.c'), '/Fe:'+str(folder/'jit_dispatch_v7.dll'),
                    '/link', str(HERE/'work/jit-runtime/jit_core.lib')],
                   env=environment, cwd=folder, check=True)
    files = [folder/'jit_dispatch.c',HERE/'native/bridge_api.h',HERE/'work/dynarmic-probe/dynarmic_probe.h']
    manifest = {'inputs':{str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                'dll':'jit_dispatch_v7.dll','dll_sha256':hashlib.sha256((folder/'jit_dispatch_v7.dll').read_bytes()).hexdigest()}
    (folder/'dispatch-build-info.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

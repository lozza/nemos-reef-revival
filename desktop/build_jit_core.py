"""Build a separate JIT core with exact instruction hooks, leaving Claude's probe intact."""
from pathlib import Path
import hashlib
import json
import subprocess
from build_native_bridge import compiler_environment

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    folder = HERE/'work/jit-runtime'
    original = (HERE/'work/dynarmic-probe/dynarmic_probe.cpp').read_text(encoding='utf-8')
    source = original.replace('#include "dynarmic_probe.h"', '#include "../dynarmic-probe/dynarmic_probe.h"\n#include "dynarmic/frontend/A32/a32_ir_emitter.h"\n#include "dynarmic/ir/terminal.h"')
    source = source.replace('if (InTrap(vaddr) || !Host(vaddr) || !Host(vaddr + 3))',
                            'if (!Host(vaddr) || !Host(vaddr + 3))')
    marker = '    std::uint8_t MemoryRead8(VAddr a) override'
    hook = '''    bool PreCodeReadHook(bool thumb, VAddr pc, Dynarmic::A32::IREmitter& ir) override {
        if (!InTrap(pc)) {
            // CP15 operations need the original Unicorn coprocessor model.
            // Stop before translation: an absent Dynarmic coprocessor can abort
            // the process rather than return an interpreter fallback.
            std::uint32_t instruction=0;
            bool available=true;
            for(unsigned i=0;i<4;i++) {
                const auto* p=Host(pc+i);
                if(!p) { available=false; break; }
                instruction|=std::uint32_t(*p)<<(i*8);
            }
            const bool wide=!thumb || (instruction&0xf800u)>=0xe800u;
            if(thumb) instruction=(instruction<<16)|(instruction>>16);
            if(available && wide && (instruction&0x0c000f00u)==0x0c000f00u) {
                ir.SetTerm(Dynarmic::IR::Term::Interpret(ir.current_location));
                return false;
            }
            return true;
        }
        ir.UpdateUpperLocationDescriptor();
        ir.BranchWritePC(ir.Imm32(pc));
        ir.ExceptionRaised(Exception::NoExecuteFault);
        ir.SetTerm(Dynarmic::IR::Term::CheckHalt{Dynarmic::IR::Term::ReturnToDispatch{}});
        return false;
    }

'''
    if marker not in source:
        raise RuntimeError('Reviewed probe structure changed')
    source = source.replace(marker, hook+marker)
    source = source.replace('std::uint64_t GetTicksRemaining() override { return ticks_left; }',
        'std::uint64_t GetTicksRemaining() override { return ticks_left > 100000 ? 100000 : ticks_left; }')
    source = source.replace('const HaltReason hr = jit->Run();',
        'HaltReason hr{}; do { hr = jit->Run(); } while (!hr && ticks_left);')
    old_write = '''        for (std::uint32_t i = 0; i < sizeof(T); i++) {
            if (!Host(vaddr + i)) {
                DataFault(vaddr, sizeof(T), true);
                return;
            }
        }
        const auto* bytes = reinterpret_cast<const std::uint8_t*>(&value);
        for (std::uint32_t i = 0; i < sizeof(T); i++)
            *Host(vaddr + i) = bytes[i];'''
    new_write = '''        const auto* bytes = reinterpret_cast<const std::uint8_t*>(&value);
        for (std::uint32_t i = 0; i < sizeof(T); i++) {
            auto* host=Host(vaddr+i);
            if(!host) { DataFault(vaddr+i,sizeof(T),true); return; }
            *host=bytes[i];
        }'''
    if old_write not in source:
        raise RuntimeError('Reviewed boundary write structure changed')
    source = source.replace(old_write,new_write)
    (folder/'jit_core.cpp').write_text(source,encoding='utf-8')
    compiler, environment = compiler_environment()
    build = HERE/'work/dynarmic-build/dynarmic'
    includes = [HERE/'work/dynarmic-src/src',HERE/'work/dynarmic-src/externals/mcl/include',
                HERE/'work/dynarmic-src/externals/fmt/include',
                HERE/'work/dynarmic-deps/boost_1_86_0']
    libraries = [build/'src/dynarmic/dynarmic.lib',build/'externals/zydis/Zydis.lib',
                 build/'externals/zydis/zycore/Zycore.lib',build/'externals/mcl/src/mcl.lib',
                 build/'externals/fmt/fmt.lib']
    subprocess.run([str(compiler),'/nologo','/O2','/MT','/LD','/std:c++20','/EHsc','/DNOMINMAX',
                    *['/I'+str(p) for p in includes],str(folder/'jit_core.cpp'),
                    '/Fe:'+str(folder/'jit_core.dll'),'/link',*[str(p) for p in libraries],
                    'user32.lib','advapi32.lib'],env=environment,cwd=folder,check=True)
    inputs = [folder/'jit_core.cpp',HERE/'work/dynarmic-probe/dynarmic_probe.h']
    manifest = {'inputs':{str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
                'dll':'jit_core.dll','dll_sha256':hashlib.sha256((folder/'jit_core.dll').read_bytes()).hexdigest()}
    (folder/'core-build-info.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

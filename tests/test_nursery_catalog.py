"""Execute Nursery reset cleanup in both desktop CPU engines."""
import ctypes as C
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'desktop'))
import nursery_catalog as catalog
from smoke_original import uc, arm


class NurseryCatalogTests(unittest.TestCase):
    def exercise(self, engine='unicorn', area_present=True, repeats=1):
        machine = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
        data, stack, stop = 0x08000000, 0x08100000, 0x08200000
        for page in {data, stack, stop, catalog.ENTRY & ~4095, catalog.DISPOSE_ALL & ~4095}:
            machine.mem_map(page, 4096)
        machine.mem_write(catalog.ENTRY, catalog.ORIGINAL)
        machine.mem_write(catalog.DISPOSE_ALL, catalog.DISPOSE_PROLOGUE)
        runtime = SimpleNamespace(machine=machine)
        catalog.install(runtime)
        catalog.install(runtime)
        category, area, cards, prototypes = data, data + 128, data + 2048, data + 3072
        def word(address, value=None):
            if value is None:
                return struct.unpack('<I', machine.mem_read(address, 4))[0]
            machine.mem_write(address, struct.pack('<I', value))
        # Existing original prototype and card vectors; only the latter resets.
        machine.mem_write(category, struct.pack('<8I', prototypes, prototypes+28*4, prototypes+28*4,
                                                cards, cards+28*4, cards+28*4, 28,
                                                area if area_present else 0))
        word(area+0x358, cards)
        word(area+0x35c, cards+28*4)
        disposed = []
        def helper(machine, address, size, context):
            if address == catalog.DISPOSE_ALL:
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R0), area)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_SP) % 8, 0)
                # Original Panel::disposeAll calls deleting destructors until
                # its child vector is empty. Model its externally visible effect.
                disposed.append((word(area+0x35c)-word(area+0x358))//4)
                word(area+0x35c, cards)
                for reg in (arm.UC_ARM_REG_R0, arm.UC_ARM_REG_R1, arm.UC_ARM_REG_R2, arm.UC_ARM_REG_R3):
                    machine.reg_write(reg, 0xdeadbeef)  # caller-saved registers
                machine.reg_write(arm.UC_ARM_REG_PC, machine.reg_read(arm.UC_ARM_REG_LR))
            else:
                self.assertEqual(address, catalog.RESUME)
                machine.reg_write(arm.UC_ARM_REG_PC, stop)
        machine.hook_add(uc.UC_HOOK_CODE, helper, begin=catalog.DISPOSE_ALL, end=catalog.DISPOSE_ALL)
        machine.hook_add(uc.UC_HOOK_CODE, helper, begin=catalog.RESUME, end=catalog.RESUME)
        library = cpu = None
        owners = []
        if engine == 'jit':
            from jit_api import load, library_path, Stop, STOP_TRAP
            path = library_path('jit_core.dll')
            if not path.exists():
                path = ROOT/'desktop/linux/lib/libjit_core.so'
            if not path.exists():
                self.skipTest('Build the native desktop engine for JIT checks')
            library = load(path)
            cpu = library.dp_create(1)
            self.assertTrue(cpu)
            for begin, end, permissions in list(machine.mem_regions()):
                length = end-begin+1
                backing = C.create_string_buffer(bytes(machine.mem_read(begin, length)), length)
                owners.append(backing)
                machine.mem_unmap(begin, length)
                machine.mem_map_ptr(begin, length, permissions, C.addressof(backing))
                self.assertEqual(library.dp_map(cpu, begin, length, C.addressof(backing)), 0)
            for address in (catalog.DISPOSE_ALL, catalog.RESUME, stop):
                self.assertEqual(library.dp_add_trap(cpu, address, 1), 0)
        registers = [getattr(arm, f'UC_ARM_REG_R{i}') for i in range(13)] + [
            arm.UC_ARM_REG_SP, arm.UC_ARM_REG_LR, arm.UC_ARM_REG_PC]
        try:
            for _ in range(repeats):
                word(category+0x10, cards+28*4)
                word(category+0x18, 28)
                word(area+0x35c, cards+28*4)
                machine.reg_write(arm.UC_ARM_REG_CPSR, 0x30)
                for index in range(4,12):
                    machine.reg_write(registers[index], 100+index)
                machine.reg_write(arm.UC_ARM_REG_R4, category)
                machine.reg_write(arm.UC_ARM_REG_R6, 0)
                machine.reg_write(arm.UC_ARM_REG_R0, category)
                machine.reg_write(arm.UC_ARM_REG_SP, stack+2048)
                machine.reg_write(arm.UC_ARM_REG_LR, stop|1)
                if engine == 'unicorn':
                    machine.emu_start(catalog.ENTRY|1, stop, count=1000)
                else:
                    pc = catalog.ENTRY|1
                    for _ in range(8):
                        for index, register in enumerate(registers):
                            library.dp_set_reg(cpu, index, machine.reg_read(register))
                        library.dp_set_cpsr(cpu, machine.reg_read(arm.UC_ARM_REG_CPSR))
                        reason = Stop()
                        self.assertTrue(library.dp_run(cpu, pc, 1000, C.byref(reason)) & STOP_TRAP)
                        machine.reg_write(arm.UC_ARM_REG_CPSR, library.dp_get_cpsr(cpu))
                        for index, register in enumerate(registers):
                            machine.reg_write(register, library.dp_get_reg(cpu, index))
                        if reason.pc == stop:
                            break
                        helper(machine, reason.pc, 0, None)
                        pc = machine.reg_read(arm.UC_ARM_REG_PC)|int(bool(machine.reg_read(arm.UC_ARM_REG_CPSR)&32))
                    else:
                        self.fail('Native cleanup did not return')
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_PC), stop)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_SP), stack+2048)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_LR), stop|1)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R0), category)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R3), prototypes)
                for index in (5,7,8,9,10,11):
                    self.assertEqual(machine.reg_read(registers[index]), 100+index)
                self.assertEqual(word(category+0x10), cards)
                self.assertEqual(word(category+0x18), 0)
                self.assertEqual(word(category), prototypes)
                self.assertEqual(word(category+4), prototypes+28*4)
                self.assertEqual(word(area+0x35c), cards if area_present else cards+28*4)
        finally:
            if cpu:
                library.dp_destroy(cpu)
        self.assertEqual(disposed, [28]*repeats if area_present else [])

    def test_repeated_refresh_disposes_previous_cards_and_keeps_prototypes(self):
        self.exercise(repeats=10)

    def test_empty_category_has_no_ui_to_dispose(self):
        self.exercise(area_present=False)

    def test_native_engine_matches_cleanup_and_null_area(self):
        self.exercise(engine='jit', repeats=10)
        self.exercise(engine='jit', area_present=False)

    def test_other_client_is_rejected_without_patching(self):
        machine = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
        machine.mem_map(catalog.ENTRY & ~4095, 4096)
        with self.assertRaisesRegex(RuntimeError, 'original Android 1.8.1'):
            catalog.install(SimpleNamespace(machine=machine))
        self.assertEqual(bytes(machine.mem_read(catalog.ENTRY, 8)), bytes(8))


if __name__ == '__main__':
    unittest.main()

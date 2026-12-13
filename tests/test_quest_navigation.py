"""Execute the desktop shortcut guard as ARM code with synthetic Nursery data."""
import struct
import ctypes as C
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'desktop'))
import quest_navigation as navigation
from smoke_original import BASE, uc, arm


class QuestNavigationTests(unittest.TestCase):
    def run_shortcut(self, name, sold=False, patched=True, seed_available=True, engine='unicorn'):
        machine = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
        data, stack, stop = 0x08000000, 0x08100000, 0x08200000
        for page in {data, stack, stop, (BASE + navigation.ENTRY) & ~4095,
                     navigation.IS_IN_SHOP & ~4095, navigation.PROTOTYPE_MANAGER & ~4095,
                     navigation.GET_PROTOTYPE & ~4095, navigation.SHOP_SCREEN & ~4095}:
            machine.mem_map(page, 4096)
        machine.mem_write(BASE + navigation.ENTRY, navigation.ORIGINAL)
        # Original isInShop checks the ShopData vector, rather than the name.
        machine.mem_write(navigation.IS_IN_SHOP, bytes.fromhex('43698269d01a8010431e98417047'))
        prototype, seed, manager, shop = data, data + 128, data + 256, data + 384
        text = name.encode('utf-16-le')
        machine.mem_write(prototype, struct.pack('<7I', 0, data + 512, len(name), len(name),
                                                  0, data + 768, data + 768 + (4 if sold else 0)))
        machine.mem_write(data + 512, text + b'\0\0')
        runtime = SimpleNamespace(machine=machine)
        if patched:
            navigation.install(runtime)
            navigation.install(runtime)  # idempotent
        events = []

        def returned(value):
            machine.reg_write(arm.UC_ARM_REG_R0, value)
            machine.reg_write(arm.UC_ARM_REG_PC, machine.reg_read(arm.UC_ARM_REG_LR))

        def helper(machine, address, size, context):
            if address == navigation.PROTOTYPE_MANAGER:
                events.append('prototype-manager')
                returned(manager)
            elif address == navigation.GET_PROTOTYPE:
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R0), manager)
                key = machine.reg_read(arm.UC_ARM_REG_R1)
                _, pointer, length, _ = struct.unpack('<4I', machine.mem_read(key, 16))
                self.assertEqual(bytes(machine.mem_read(pointer, length * 2)).decode('utf-16-le'), 'seed_coin')
                events.append('seed-lookup')
                returned(seed if seed_available else 0)
            elif address == navigation.SHOP_SCREEN:
                events.append('shop-screen')
                returned(shop)
            elif address == navigation.RESUME:
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R0), shop)
                self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R2), 0)
                events.append(('select', machine.reg_read(arm.UC_ARM_REG_R1)))
                machine.reg_write(arm.UC_ARM_REG_PC, stop)
            elif address == navigation.EXIT:
                events.append('no-target')
                machine.reg_write(arm.UC_ARM_REG_PC, stop)

        machine.hook_add(uc.UC_HOOK_CODE, helper)
        machine.reg_write(arm.UC_ARM_REG_CPSR, 0x30)
        machine.reg_write(arm.UC_ARM_REG_SP, stack + 2048)
        machine.reg_write(arm.UC_ARM_REG_LR, stop | 1)
        machine.reg_write(arm.UC_ARM_REG_R4, prototype)
        machine.reg_write(arm.UC_ARM_REG_R5, 123)
        machine.reg_write(arm.UC_ARM_REG_R7, 456)
        before = bytes(machine.mem_read(data, 1024))
        if engine == 'unicorn':
            machine.emu_start((BASE + navigation.ENTRY) | 1, stop, count=2000)
        else:
            from jit_api import load, library_path, Stop, STOP_TRAP
            path = library_path('jit_core.dll')
            if not path.exists():
                path = ROOT / 'desktop/linux/lib/libjit_core.so'
            if not path.exists():
                self.skipTest('Build the native desktop engine to run the JIT comparison')
            library = load(path)
            cpu = library.dp_create(1)
            self.assertTrue(cpu)
            backing = []
            registers = [getattr(arm, f'UC_ARM_REG_R{i}') for i in range(13)] + [
                arm.UC_ARM_REG_SP, arm.UC_ARM_REG_LR, arm.UC_ARM_REG_PC]
            try:
                for begin, end, _ in machine.mem_regions():
                    buffer = C.create_string_buffer(bytes(machine.mem_read(begin, end - begin + 1)))
                    backing.append(buffer)
                    self.assertEqual(library.dp_map(cpu, begin, end - begin + 1, C.addressof(buffer)), 0)
                traps = (navigation.PROTOTYPE_MANAGER, navigation.GET_PROTOTYPE,
                         navigation.SHOP_SCREEN, navigation.RESUME, navigation.EXIT, stop)
                for address in traps:
                    self.assertEqual(library.dp_add_trap(cpu, address, 1), 0)
                pc = (BASE + navigation.ENTRY) | 1
                for _ in range(20):
                    for index, register in enumerate(registers):
                        library.dp_set_reg(cpu, index, machine.reg_read(register))
                    library.dp_set_cpsr(cpu, machine.reg_read(arm.UC_ARM_REG_CPSR))
                    reason = Stop()
                    self.assertTrue(library.dp_run(cpu, pc, 2000, C.byref(reason)) & STOP_TRAP,
                                    (reason.reasons, hex(reason.pc)))
                    machine.reg_write(arm.UC_ARM_REG_CPSR, library.dp_get_cpsr(cpu))
                    for index, register in enumerate(registers):
                        machine.reg_write(register, library.dp_get_reg(cpu, index))
                    if reason.pc == stop:
                        break
                    helper(machine, reason.pc, 0, None)
                    pc = machine.reg_read(arm.UC_ARM_REG_PC) | (
                        1 if machine.reg_read(arm.UC_ARM_REG_CPSR) & 0x20 else 0)
                else:
                    self.fail('Native shortcut did not return')
            finally:
                library.dp_destroy(cpu)
        self.assertEqual(machine.reg_read(arm.UC_ARM_REG_PC), stop)
        self.assertEqual(machine.reg_read(arm.UC_ARM_REG_SP), stack + 2048)
        self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R5), 123)
        self.assertEqual(machine.reg_read(arm.UC_ARM_REG_R7), 456)
        self.assertEqual(bytes(machine.mem_read(data, 1024)), before)
        return events, prototype, seed

    def test_old_shortcut_selects_unsold_target_but_guard_selects_seed(self):
        old, prototype, _ = self.run_shortcut('rare_plant_thalassodendron_green', patched=False)
        self.assertEqual(old[-1], ('select', prototype))
        fixed, _, seed = self.run_shortcut('rare_plant_thalassodendron_green')
        self.assertEqual(fixed, ['prototype-manager', 'seed-lookup', 'shop-screen', ('select', seed)])

    def test_other_unsold_rare_plant_objectives_use_seed_too(self):
        for name in ('rare_plant_thalassodendron_blue', 'rare_plant_cabbage', 'rare_plant_halimeda_green'):
            with self.subTest(name=name):
                events, _, seed = self.run_shortcut(name)
                self.assertEqual(events[-1], ('select', seed))

    def test_ordinary_plants_seeds_and_genuinely_sold_rare_cards_keep_target(self):
        for name, sold in (('coral_fan', True), ('seed_coin', True),
                           ('plant_table_yellow', True), ('rare_plant_special', True),
                           ('rare_planting_other', False)):
            with self.subTest(name=name):
                events, prototype, _ = self.run_shortcut(name, sold=sold)
                self.assertEqual(events, ['shop-screen', ('select', prototype)])

    def test_missing_fallback_cannot_select_null_item(self):
        events, _, _ = self.run_shortcut('rare_plant_thalassodendron_green', seed_available=False)
        self.assertEqual(events[-1], 'no-target')
        self.assertFalse(any(isinstance(event, tuple) for event in events))

    def test_different_client_is_rejected_before_any_patch_is_written(self):
        machine = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
        machine.mem_map((BASE + navigation.ENTRY) & ~4095, 4096)
        with self.assertRaisesRegex(RuntimeError, 'original Android 1.8.1'):
            navigation.install(SimpleNamespace(machine=machine))
        self.assertEqual(bytes(machine.mem_read(BASE + navigation.ENTRY, 8)), bytes(8))

    def test_native_jit_redirects_unsold_rare_plant_and_retains_normal_card(self):
        events, _, seed = self.run_shortcut('rare_plant_thalassodendron_green', engine='jit')
        self.assertEqual(events[-1], ('select', seed))
        events, prototype, _ = self.run_shortcut('coral_fan', sold=True, engine='jit')
        self.assertEqual(events, ['shop-screen', ('select', prototype)])


if __name__ == '__main__':
    unittest.main()

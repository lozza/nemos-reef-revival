"""The native result screen should still work for real rounds and other games."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'desktop'))
import squirt_recovery as recovery


class SquirtRecoveryTests(unittest.TestCase):
    def test_idle_guard_preserves_active_rounds_and_skips_orphaned_results(self):
        for name, active, redirected in (
                ('minigame_squirt', False, True),
                ('minigame_squirt_tutorial', False, True),
                ('minigame_squirt', True, False),
                ('time_event_bruce', False, True),
                ('time_event_bruce', True, False)):
            with self.subTest(name=name, active=active):
                machine = recovery.uc.Uc(recovery.uc.UC_ARCH_ARM, recovery.uc.UC_MODE_ARM)
                data = 0x08000000
                for page in (data, recovery.RESULT_ENTRY & ~4095, recovery.GAME_MANAGER & ~4095):
                    machine.mem_map(page, 4096)
                machine.mem_write(data + 12, struct.pack('<II', data + 0x200, len(name)))
                machine.mem_write(data + 0x200, name.encode('utf-16-le'))
                machine.mem_write(data + 0x300, struct.pack('<I', data + 0x400 if active else 0))
                machine.mem_write(recovery.GAME_MANAGER, struct.pack('<I', data + 0x300))
                machine.reg_write(recovery.arm.UC_ARM_REG_R4, data)
                machine.reg_write(recovery.arm.UC_ARM_REG_PC, recovery.RESULT_ENTRY | 1)
                recovery.recover_idle_result(machine, recovery.RESULT_ENTRY, 2, None)
                idle = recovery.IDLE_UPDATE if name.startswith('minigame_squirt') else recovery.RETURN_UPDATE
                expected = idle if redirected else recovery.RESULT_ENTRY
                self.assertEqual(machine.reg_read(recovery.arm.UC_ARM_REG_PC), expected)
                self.assertEqual(struct.unpack('<I', machine.mem_read(data + recovery.MODE_OFFSET, 4))[0],
                                 int(redirected))

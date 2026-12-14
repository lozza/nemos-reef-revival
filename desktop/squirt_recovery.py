"""Suppress orphaned minigame result dialogs on Windows."""
import struct
import sys

from smoke_original import BASE, arm, uc

RESULT_ENTRY = BASE + 0x3bf3e0
RESULT_PROLOGUE = bytes.fromhex('201ce0f787fa0028')
IDLE_UPDATE = BASE + 0x3bf598
RETURN_UPDATE = BASE + 0x3bf546
GAME_MANAGER = BASE + 0xd4f0d0
MODE_OFFSET = 0x14c
QUEST_IDS = {name.encode('utf-16-le') for name in
             ('minigame_squirt', 'minigame_squirt_tutorial', 'minigame_squirt_tutorial_01')}


def recover_idle_result(machine, address, size, context):
    quest = machine.reg_read(arm.UC_ARM_REG_R4)
    # Quest::getId returns the string at +8.
    pointer, length = struct.unpack('<II', machine.mem_read(quest + 12, 8))
    manager, = struct.unpack('<I', machine.mem_read(GAME_MANAGER, 4))
    if manager and any(machine.mem_read(manager, 4)):
        return  # The native manager still owns a round. Let it show the result.
    machine.mem_write(quest + MODE_OFFSET, struct.pack('<I', 1))
    is_squirt = (length in (15, 24, 27) and bytes(machine.mem_read(pointer, length * 2)) in QUEST_IDS)
    # The idle branch refreshes Squirt's HUD. Other minigames have no idle HUD.
    machine.reg_write(arm.UC_ARM_REG_PC, (IDLE_UPDATE if is_squirt else RETURN_UPDATE) | 1)


def install(runtime):
    if sys.platform != 'win32':
        return False
    machine = runtime.machine
    if bytes(machine.mem_read(RESULT_ENTRY, len(RESULT_PROLOGUE))) != RESULT_PROLOGUE:
        return False
    machine.hook_add(uc.UC_HOOK_CODE, recover_idle_result, begin=RESULT_ENTRY, end=RESULT_ENTRY)
    return True

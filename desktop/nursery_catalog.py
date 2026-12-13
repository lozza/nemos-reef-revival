"""Dispose old Nursery cards before the original catalogue loader resets them.

Android 1.8.1's async catalogue callback resets each category's ShopItem vector
and loading cursor, but leaves the owned cards in its ShopSpringArea. Loading
again appends a second set of cards. Dispose those UI children through the
original Panel implementation before forgetting their pointers. This is only
the catalogue-reset call site, never ShopCategory destruction (whose parent UI
may already have been deleted). Original visibility, prices and loading remain.
"""
import struct

from smoke_original import BASE

CODE = 0x02e00000
ENTRY = BASE + 0x5bf704
ORIGINAL = bytes.fromhex('a661fdf7c5fe2368')
RESUME = ENTRY + len(ORIGINAL)
DISPOSE_ALL = BASE + 0x98cc20
DISPOSE_PROLOGUE = bytes.fromhex('70b5d626d725041cb600ad00a3596259')


def cleanup_code():
    # Called inside initPrototypesForEachCategory, with r0/r4 = category,
    # r6 = 0. Its original loop and vector assignment continue at RESUME.
    words = [
        0xb501,  # push {r0,lr}: aligned stack, preserve category and caller LR
        0x61a6,  # str r6,[r4,#0x18]: original loading cursor reset
        0x69e0,  # ldr r0,[r4,#0x1c]: category's owned ShopSpringArea
        0x2800,  # cmp r0,#0
        0xd001,  # beq restore (empty/incomplete UI)
        0x4b05,  # ldr r3,[pc,#20]: original Panel::disposeAll, Thumb pointer
        0x4798,  # blx r3: destroys/detaches children using original destructors
        0xbc03,  # restore: pop {r0,r1}
        0x468e,  # mov lr,r1
        0x68c3,  # ldr r3,[r0,#0xc]: original deleteShopItems
        0x6103,  # str r3,[r0,#0x10]: clear card pointer vector
        0x6823,  # ldr r3,[r4]: displaced original prototype-vector load
        0x4902,  # ldr r1,[pc,#8]: continuation
        0x4708,  # bx r1
        0x46c0, 0x46c0,  # align literal pool
    ]
    return struct.pack('<16H2I', *words, DISPOSE_ALL | 1, RESUME | 1)


def install(runtime):
    if getattr(runtime, 'nursery_catalog', None):
        return
    for address, expected in ((ENTRY, ORIGINAL), (DISPOSE_ALL, DISPOSE_PROLOGUE)):
        if bytes(runtime.machine.mem_read(address, len(expected))) != expected:
            raise RuntimeError('Nursery cleanup requires the original Android 1.8.1 client')
    runtime.machine.mem_map(CODE, 4096)
    runtime.machine.mem_write(CODE, cleanup_code())
    runtime.machine.mem_write(ENTRY, bytes.fromhex('004b1847') + struct.pack('<I', CODE | 1))
    runtime.machine.ctl_remove_cache(ENTRY, ENTRY + len(ORIGINAL))
    runtime.nursery_catalog = {'dispose_cards_before_catalogue_reset': True,
                               'entry': hex(ENTRY), 'guard': hex(CODE)}

"""Keep rare-plant quest shortcuts on the Nursery's purchasable seed cards.

Original 1.8.1 quest::open_shop selects the requested prototype even when it
has no ShopData. Rare plants are seed results, not shop entries. Select the
Mystery Seed instead only for an unsold rare_plant_* target. The quest condition,
owned-plant camera shortcut, growth, rewards, APK and save are unchanged.
The guard is guest Thumb code, shared by the interpreter and desktop JIT.
"""
import struct

from smoke_original import BASE

CODE = 0x02d00000
ENTRY = 0x7f9f90
ORIGINAL = bytes.fromhex('c3f5bcfa211c0022')
RESUME = BASE + 0x7f9f98
EXIT = BASE + 0x7f9f48
IS_IN_SHOP = BASE + 0x38da9c
PROTOTYPE_MANAGER = BASE + 0x38553c
GET_PROTOTYPE = BASE + 0x384e3c
SHOP_SCREEN = BASE + 0x5bd50c
PREFIX = 'rare_plant_'
SEED = 'seed_coin'


def guard_code():
    """Small position-fixed Thumb guard, with a checked PC-relative literal pool."""
    code = bytearray()
    labels, branches, literals = {}, [], []

    def emit(value):
        code.extend(struct.pack('<H', value))

    def literal(register, value):
        literals.append((len(code), register, value))
        emit(0)

    def branch(condition, label):
        branches.append((len(code), condition, label))
        emit(0)

    def call(address):
        literal(3, address | 1)
        emit(0x4798)  # blx r3

    emit(0x68a0)  # ldr r0,[r4,#8]: requested prototype's String length
    emit(0x2800 | len(PREFIX))
    branch(3, 'normal')  # blo
    emit(0x6860)  # ldr r0,[r4,#4]: UTF-16 characters (getId returns this)
    literal(1, CODE + 0x300)
    emit(0x2600 | len(PREFIX))  # prefix length in r6; open_shop saved caller r6
    labels['prefix'] = len(code)
    emit(0x8802)  # ldrh r2,[r0]
    emit(0x880b)  # ldrh r3,[r1]
    emit(0x429a)  # cmp r2,r3
    branch(1, 'normal')  # bne
    emit(0x3002)  # adds r0,#2
    emit(0x3102)  # adds r1,#2
    emit(0x3e01)  # subs r6,#1
    branch(1, 'prefix')
    emit(0x4620)  # mov r0,r4
    call(IS_IN_SHOP)
    emit(0x2800)  # cmp r0,#0
    branch(1, 'normal')  # a genuinely sold rare prototype keeps its own card
    call(PROTOTYPE_MANAGER)
    literal(1, CODE + 0x340)
    call(GET_PROTOTYPE)
    emit(0x2800)
    branch(0, 'exit')  # don't select a null prototype
    emit(0x4604)  # mov r4,r0: use seed for navigation, never change the QTask
    labels['normal'] = len(code)
    call(SHOP_SCREEN)
    emit(0x4621)  # mov r1,r4
    emit(0x2200)  # movs r2,#0
    literal(3, RESUME | 1)
    emit(0x4718)  # bx r3; resume original setActiveItem call + cleanup
    labels['exit'] = len(code)
    literal(3, EXIT | 1)
    emit(0x4718)
    for offset, condition, label in branches:
        delta = labels[label] - offset - 4
        if delta % 2 or not -256 <= delta <= 254:
            raise ValueError('Quest navigation branch out of range')
        struct.pack_into('<H', code, offset, 0xd000 | condition << 8 | (delta // 2 & 255))
    while len(code) % 4:
        emit(0x46c0)
    for offset, register, value in literals:
        delta = len(code) - ((offset + 4) & ~3)
        if delta % 4 or not 0 <= delta <= 1020:
            raise ValueError('Quest navigation literal out of range')
        struct.pack_into('<H', code, offset, 0x4800 | register << 8 | delta // 4)
        code.extend(struct.pack('<I', value))
    if len(code) > 0x300:
        raise ValueError('Quest guard overlaps its constants')
    code.extend(bytes(0x300 - len(code)))
    code.extend(PREFIX.encode('utf-16-le') + b'\0\0')
    code.extend(bytes(0x340 - len(code)))
    # A read-only String key. PrototypeManager's map comparison reads only its
    # character pointer and length; it neither owns nor destroys this key.
    code.extend(struct.pack('<4I', 0, CODE + 0x360, len(SEED), len(SEED)))
    code.extend(bytes(0x360 - len(code)))
    code.extend(SEED.encode('utf-16-le') + b'\0\0')
    return bytes(code)


def install(runtime):
    if getattr(runtime, 'quest_navigation', None):
        return
    checks = [(BASE + ENTRY, ORIGINAL),
              (IS_IN_SHOP, bytes.fromhex('43698269d01a8010431e98417047'))]
    for address, expected in checks:
        if bytes(runtime.machine.mem_read(address, len(expected))) != expected:
            raise RuntimeError('Quest navigation requires the original Android 1.8.1 client')
    body = guard_code()
    runtime.machine.mem_map(CODE, 4096)
    runtime.machine.mem_write(CODE, body)
    # Entry is word aligned. ldr r3,[pc,#0]; bx r3; absolute Thumb address.
    runtime.machine.mem_write(BASE + ENTRY, bytes.fromhex('004b1847') + struct.pack('<I', CODE | 1))
    runtime.machine.ctl_remove_cache(BASE + ENTRY, BASE + ENTRY + len(ORIGINAL))
    runtime.quest_navigation = {'unsold_rare_plant_shortcut': SEED,
                                'entry': hex(BASE + ENTRY), 'guard': hex(CODE)}

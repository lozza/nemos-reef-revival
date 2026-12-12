"""App-local PE compatibility for Unicorn's setjmp/longjmp engine.

PyInstaller documents the requirement for a launcher without CFG:
https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html#windows-executables-and-control-flow-guard-cfg
Only the newly built unsigned application's CFG opt-in flag and PE checksum
are adjusted. No code, bundled archive, system binary or Windows setting changes.
"""
import struct
from pathlib import Path


def configure_unicorn_launcher(executable):
    import pefile
    executable = Path(executable)
    original = executable.read_bytes()
    pe = pefile.PE(data=original)
    security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
    if security.Size:
        raise RuntimeError('Launcher compatibility must be configured before signing')
    field = pe.OPTIONAL_HEADER.get_field_absolute_offset('DllCharacteristics')
    checksum = pe.OPTIONAL_HEADER.get_field_absolute_offset('CheckSum')
    previous = pe.OPTIONAL_HEADER.DllCharacteristics
    updated = bytearray(original)
    struct.pack_into('<H', updated, field, previous & ~0x4000)
    modified = pefile.PE(data=bytes(updated))
    struct.pack_into('<I', updated, checksum, modified.generate_checksum())
    permitted = set(range(field, field + 2)) | set(range(checksum, checksum + 4))
    if any(a != b and offset not in permitted for offset, (a, b) in enumerate(zip(original, updated))):
        raise RuntimeError('Unexpected change outside launcher compatibility fields')
    executable.write_bytes(updated)
    verified = pefile.PE(str(executable))
    if verified.OPTIONAL_HEADER.DllCharacteristics & 0x4000:
        raise RuntimeError('Unicorn-incompatible launcher flag remains enabled')
    return {'cfg_before': bool(previous & 0x4000), 'cfg_after': False,
            'changed_fields': ['DllCharacteristics.CFG', 'CheckSum'],
            'code_and_archive_unchanged': True}

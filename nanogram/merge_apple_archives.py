"""Merge Apple archives, omitting verified empty assembler objects."""

import mmap
import struct
import sys
from pathlib import Path

ARCHIVE_MAGIC = b"!<arch>\n"
ARCHIVE_HEADER_SIZE = 60


def is_empty_macho(data, start, size):
    # The Apple arm64 assembler emits a 336-byte MH_OBJECT for an empty unit.
    # Require its complete layout. Other Mach-O objects, including objects
    # with metadata, debug sections, or an unfamiliar layout, stay in the archive.
    if size != 336:
        return False
    if struct.unpack_from("<8I", data, start) != (
        0xFEEDFACF,
        0x0100000C,
        0,
        1,
        4,
        280,
        0x2000,
        0,
    ):
        return False

    # LC_SEGMENT_64 with one empty __TEXT,__text section and no relocations.
    segment = struct.unpack_from("<II16sQQQQiiII", data, start + 32)
    if segment != (0x19, 152, b"\0" * 16, 0, 0, 312, 0, 7, 7, 1, 0):
        return False
    section = struct.unpack_from("<16s16sQQ8I", data, start + 104)
    if section != (
        b"__text".ljust(16, b"\0"),
        b"__TEXT".ljust(16, b"\0"),
        0,
        0,
        312,
        0,
        0,
        0,
        0x80000000,
        0,
        0,
        0,
    ):
        return False

    # LC_BUILD_VERSION, followed by LC_SYMTAB and LC_DYSYMTAB with just
    # the assembler's local ltmp0 label and no imports or exports.
    command, command_size, platform, _, _, tool_count = struct.unpack_from(
        "<6I", data, start + 184
    )
    if (command, command_size, platform, tool_count) != (0x32, 24, 1, 0):
        return False
    if struct.unpack_from("<6I", data, start + 208) != (0x02, 24, 312, 1, 328, 8):
        return False
    if struct.unpack_from("<20I", data, start + 232) != (
        0x0B,
        80,
        0,
        1,
        1,
        0,
        1,
        0,
        *([0] * 12),
    ):
        return False
    return struct.unpack_from("<IBBHQ8s", data, start + 312) == (
        1,
        0x0E,
        1,
        0,
        0,
        b"\0ltmp0\0\0",
    )


def filter_archive(source, destination):
    if source.stat().st_size < len(ARCHIVE_MAGIC):
        return source
    with (
        source.open("rb") as stream,
        mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as archive,
    ):
        if archive[: len(ARCHIVE_MAGIC)] != ARCHIVE_MAGIC:
            return source

        retained = []
        removed_empty = False
        offset = len(ARCHIVE_MAGIC)
        while offset < len(archive):
            header = archive[offset : offset + ARCHIVE_HEADER_SIZE]
            if len(header) != ARCHIVE_HEADER_SIZE or header[58:] != b"`\n":
                return source
            size_field = header[48:58].strip()
            if not size_field.isdigit():
                return source
            size = int(size_field)
            data_start = offset + ARCHIVE_HEADER_SIZE
            member_end = data_start + size + (size % 2)
            if member_end > len(archive):
                return source

            name = header[:16].rstrip()
            name_size = 0
            if name.startswith(b"#1/"):
                length = name[3:]
                if not length.isdigit() or int(length) > size:
                    return source
                name_size = int(length)
                name = archive[data_start : data_start + name_size].rstrip(b"\0")
            elif name.startswith(b"/"):
                # Fat and non-BSD archives are handled by libtool unchanged.
                return source

            if name in (
                b"__.SYMDEF",
                b"__.SYMDEF SORTED",
                b"__.SYMDEF_64",
                b"__.SYMDEF_64 SORTED",
            ):
                # Member offsets change. libtool builds a new index.
                pass
            elif is_empty_macho(archive, data_start + name_size, size - name_size):
                removed_empty = True
            elif retained and retained[-1][1] == offset:
                retained[-1] = (retained[-1][0], member_end)
            else:
                retained.append((offset, member_end))
            offset = member_end

        if not removed_empty:
            return source
        if not retained:
            return None

        with destination.open("wb") as filtered, memoryview(archive) as view:
            filtered.write(ARCHIVE_MAGIC)
            for begin, end in retained:
                filtered.write(view[begin:end])
        return destination


def write_file_list(file_list, archives):
    file_list.parent.mkdir(exist_ok=True)
    inputs = []
    for index, archive in enumerate(archives):
        filtered = filter_archive(archive, file_list.parent / f"{index}.a")
        if filtered is not None:
            inputs.append(str(filtered))
    file_list.write_text("\n".join(inputs) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_file_list(Path(sys.argv[1]), [Path(argument) for argument in sys.argv[2:]])

import struct
import tempfile
import unittest
from pathlib import Path

import merge_apple_archives as merge


def empty_object():
    header = struct.pack("<8I", 0xFEEDFACF, 0x0100000C, 0, 1, 4, 280, 0x2000, 0)
    segment = struct.pack("<II16sQQQQiiII", 0x19, 152, b"", 0, 0, 312, 0, 7, 7, 1, 0)
    section = struct.pack(
        "<16s16sQQ8I", b"__text", b"__TEXT", 0, 0, 312, 0, 0, 0, 0x80000000, 0, 0, 0
    )
    version = struct.pack("<6I", 0x32, 24, 1, 0x1A0000, 0x1B0300, 0)
    symtab = struct.pack("<6I", 0x2, 24, 312, 1, 328, 8)
    dysymtab = struct.pack("<20I", 0xB, 80, 0, 1, 1, 0, 1, 0, *([0] * 12))
    symbols = struct.pack("<IBBHQ8s", 1, 0xE, 1, 0, 0, b"\0ltmp0\0\0")
    return header + segment + section + version + symtab + dysymtab + symbols


def member(name, data):
    name = name.encode()
    name += b"\0" * (-len(name) % 4)
    payload = name + data
    tag = f"#1/{len(name)}".encode().ljust(16)
    header = tag + b"0".ljust(12) + b"0".ljust(6) * 2 + b"100644".ljust(8)
    header += str(len(payload)).encode().ljust(10) + b"`\n"
    return header + payload + (b"\n" if len(payload) % 2 else b"")


class ArchiveFilterTest(unittest.TestCase):
    def test_strict_empty_object_detection(self):
        data = empty_object()
        self.assertTrue(merge.is_empty_macho(data, 0, len(data)))
        for offset, change in [(4, 7), (69, 1), (143, 1), (316, 0xF), (330, ord("s"))]:
            with self.subTest(offset=offset):
                changed = bytearray(data)
                changed[offset] = change
                self.assertFalse(merge.is_empty_macho(changed, 0, len(changed)))
        self.assertFalse(merge.is_empty_macho(data[:-1], 0, len(data) - 1))

    def test_preserves_members_with_repeated_names_and_data(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.a"
            filtered = Path(directory) / "filtered.a"
            nonempty = (
                member("repeated.o", b"code"),
                member("repeated.o", b"more code"),
            )
            original.write_bytes(
                b"!<arch>\n"
                + member("__.SYMDEF SORTED", b"old index")
                + nonempty[0]
                + member("repeated.o", empty_object())
                + nonempty[1]
            )
            self.assertEqual(merge.filter_archive(original, filtered), filtered)
            self.assertEqual(filtered.read_bytes(), b"!<arch>\n" + b"".join(nonempty))

    def test_empty_archive_can_be_omitted(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.a"
            filtered = Path(directory) / "filtered.a"
            original.write_bytes(b"!<arch>\n" + member("empty.o", empty_object()))
            self.assertIsNone(merge.filter_archive(original, filtered))
            self.assertFalse(filtered.exists())

    def test_unrecognized_inputs_pass_through_intact(self):
        for data in (
            b"",
            b"fat archive",
            b"!<arch>\n" + member("keep.o", b"keep"),
            b"!<arch>\n" + member("drop.o", empty_object()) + b"broken",
        ):
            with (
                self.subTest(size=len(data)),
                tempfile.TemporaryDirectory() as directory,
            ):
                original = Path(directory) / "original.a"
                filtered = Path(directory) / "filtered.a"
                original.write_bytes(data)
                self.assertEqual(merge.filter_archive(original, filtered), original)
                self.assertFalse(filtered.exists())


if __name__ == "__main__":
    unittest.main()

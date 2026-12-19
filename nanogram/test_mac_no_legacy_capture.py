"""The Mac build must not compile the screen and window capturers that use obsoleted macOS APIs (pure Python, no build).

CGDisplayStream, CGWindowListCreateImage and CGDisplayCreateImage are obsoleted in macOS 15. The Mac build of this
library targets the app's deployment target (macOS 26), so the files that call them are not in the Mac CMake list;
nanogram/mac/desktop_capture_stubs.mm provides the two factory functions they used to define.

Run: python3 -I nanogram/test_mac_no_legacy_capture.py   (from the repository root)
"""
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REMOVED = [
    "modules/desktop_capture/mac/screen_capturer_mac.mm",
    "modules/desktop_capture/mac/desktop_frame_cgimage.mm",
    "modules/desktop_capture/mac/desktop_frame_provider.mm",
    "modules/desktop_capture/mac/desktop_frame_utils.cc",
    "modules/desktop_capture/screen_capturer_darwin.mm",
    "modules/desktop_capture/window_capturer_mac.mm",
]
OBSOLETED = re.compile(r"\b(CGDisplayStreamCreate\w*|CGWindowListCreateImage\w*|CGDisplayCreateImage\w*)\s*\(")


def cmake_sources():
    text = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
    return {line.strip() for line in text.splitlines() if re.match(r"\s+\S+\.(cc|mm|m|h)\s*$", line)}


class MacLegacyCapture(unittest.TestCase):
    def test_removed_files_are_not_in_the_cmake_source_list(self):
        sources = cmake_sources()
        for name in REMOVED:
            self.assertNotIn(name, sources, name)

    def test_removed_files_are_not_in_the_generated_mac_list(self):
        listed = set((ROOT / "nanogram/build-files/mac-cmake.txt").read_text(encoding="utf-8").split())
        for name in REMOVED:
            self.assertNotIn(name, listed, name)

    def test_stub_is_in_both_lists(self):
        stub = "nanogram/mac/desktop_capture_stubs.mm"
        self.assertIn(stub, cmake_sources())
        self.assertIn(stub, set((ROOT / "nanogram/build-files/mac-cmake.txt").read_text(encoding="utf-8").split()))

    def test_no_compiled_mac_source_calls_an_obsoleted_capture_api(self):
        compiled = [n for n in (ROOT / "nanogram/build-files/mac-cmake.txt").read_text(encoding="utf-8").split()
                    if n.endswith((".mm", ".m", ".cc")) and ("desktop_capture" in n or n.startswith("nanogram/"))]
        hits = []
        for name in compiled:
            path = ROOT / name
            if not path.exists():
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if OBSOLETED.search(line.split("//", 1)[0]):
                    hits.append(f"{name}:{number}")
        self.assertEqual(hits, [])

    def test_generated_list_is_current(self):
        out = subprocess.run([sys.executable, "-I", "nanogram/gen_build_lists.py", "mac"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        self.assertEqual(out, (ROOT / "nanogram/build-files/mac-cmake.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

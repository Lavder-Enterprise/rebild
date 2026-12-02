"""Tests on small synthetic apps built with clang. Run: python3 -m unittest discover tests"""

from __future__ import annotations

import contextlib
import io
import json
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rebild import attest, build, bundle, changes, compare, explain, images, macho, nib, profile, recipe, report, watch  # noqa: E402
from rebild import report as report_module  # noqa: E402
from rebild.cli import main  # noqa: E402

HAVE_CLANG = shutil.which("clang") is not None and sys.platform == "darwin"
# The small test builds need megabytes, not the 20 GB that a real build asks for before it starts.
os.environ.setdefault("REBILD_MIN_FREE_GB", "1")

C_SOURCE = r"""
#include <stdio.h>
int main(int argc, char **argv) {
    printf("%s %d\n", MESSAGE, argc);
    printf("built from %s\n", __FILE__);
    return 0;
}
"""


def compile_c(out: Path, message: str = "hello", src_dir: Path = None, archs=("arm64", "x86_64"), sdk: str = None, sign: bool = False) -> Path:
    """Compile a tiny C program. src_dir changes the path that __FILE__ records."""
    src_dir = src_dir or out.parent
    src_dir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    src = src_dir / "main.c"
    src.write_text(C_SOURCE)
    arch_flags = [x for a in archs for x in ("-arch", a)]
    obj = src_dir / "main.o"
    # Compile and link separately, like Xcode: a one-step clang call links a randomly
    # named temporary object, whose name ends up in the debug map.
    env = dict(os.environ, ZERO_AR_DATE="1")
    compile_cmd = ["clang", "-c", "-O2", f"-DMESSAGE=\"{message}\"", str(src), "-o", str(obj), "-mmacosx-version-min=13.0"]
    # ld folds the absolute output path into LC_UUID, so always link to the same path
    # inside src_dir and copy the result afterwards.
    linked = src_dir / "linked"
    link_cmd = ["clang", str(obj), "-o", str(linked), "-mmacosx-version-min=13.0", "-Wl,-S", "-Wl,-reproducible"]
    if sdk:
        link_cmd += [f"-Wl,-platform_version,macos,13.0,{sdk}"]
    if not sign:
        link_cmd += ["-Wl,-no_adhoc_codesign"]
    for cmd in (compile_cmd + arch_flags, link_cmd + arch_flags):
        r = subprocess.run(cmd, cwd=str(src_dir), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode:
            raise AssertionError(f"{' '.join(cmd)} failed: {r.stdout}")
    shutil.copy2(linked, out)
    return out


def make_app(root: Path, name: str = "Demo", exe: Path = None, info: dict = None, resources: dict = None) -> Path:
    app = root / f"{name}.app"
    (app / "Contents" / "MacOS").mkdir(parents=True)
    (app / "Contents" / "Resources").mkdir()
    plist = {
        "CFBundleExecutable": name,
        "CFBundleIdentifier": "org.example.demo",
        "CFBundleShortVersionString": "1.0",
        "CFBundleVersion": "1",
        "DTXcodeBuild": "27B52",
        "DTSDKBuild": "26B118",
        "BuildMachineOSBuild": "26B131",
    }
    plist.update(info or {})
    with open(app / "Contents" / "Info.plist", "wb") as f:
        plistlib.dump(plist, f)
    if exe is not None:
        shutil.copy2(exe, app / "Contents" / "MacOS" / name)
    for rel, text in (resources or {"hello.txt": "hello\n"}).items():
        (app / "Contents" / "Resources" / rel).write_text(text)
    return app


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rebild-test-"))
        # clang, codesign and rebild itself leave files and empty folders in TMPDIR:
        # point it inside the test folder, so that they go away with it.
        self._tmpdir = os.environ.get("TMPDIR")
        (self.tmp / "tmp").mkdir()
        os.environ["TMPDIR"] = str(self.tmp / "tmp") + "/"
        tempfile.tempdir = None

    def tearDown(self):
        if self._tmpdir is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = self._tmpdir
        tempfile.tempdir = None
        shutil.rmtree(self.tmp, ignore_errors=True)


class PureFunctions(unittest.TestCase):
    def test_reports_hide_private_paths(self):
        home = "/Users/tester"  # a made-up home, so the test does not depend on the machine
        data = {
            "input": {"path": home + "/Work Folder/lab/downloads/Demo/Demo 1.0.zip"},
            "log": home + "/Work Folder/lab/runs/demo/rebuild/xcodebuild.log",
            "roots": ["/Users/someone/Projects/demo/Kit/", "/Users/runner/work/demo/demo/", "/Users/Shared/x/"],
            "line": "| Input | " + home + "/a/b/c/Demo.dmg | " + home + "/a/b/rebuild/Demo.app |",
            "bare": home,
        }
        out = report_module.redact(data, home=home)
        text = json.dumps(out)
        self.assertNotIn(home, text)
        self.assertNotIn("Work Folder", text)
        self.assertNotIn("someone", text)
        self.assertEqual(out["input"]["path"], "Demo/Demo 1.0.zip")
        self.assertEqual(out["log"], "rebuild/xcodebuild.log")
        self.assertEqual(out["roots"], ["/Users/[user]/Projects/demo/Kit/", "/Users/runner/work/demo/demo/", "/Users/Shared/x/"])
        self.assertEqual(out["line"], "| Input | c/Demo.dmg | rebuild/Demo.app |")
        # With the real home of a CI runner, its own paths are shortened too.
        self.assertEqual(report_module.redact_text("/Users/runner/work/x/y/z.zip", home="/Users/runner"), "y/z.zip")

    def test_component_of(self):
        self.assertEqual(compare.component_of("Contents/MacOS/App"), "")
        self.assertEqual(
            compare.component_of("Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/MacOS/Installer"),
            "Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc",
        )
        self.assertEqual(compare.component_of("Contents/Frameworks/Kit.framework/Versions/A/Kit"), "Contents/Frameworks/Kit.framework")

    def test_explain_names_build_machine_causes(self):
        lines = " ".join(explain._cause_lines({"causes": [
            {"id": "toolchain", "evidence": {"linked arm64": ["SDK 26.5, ld 1267.0", "SDK 27.2, ld 27106.1"]}},
            {"id": "scroll-bars", "evidence": ["a.nib"]},
            {"id": "locale", "evidence": ["b.nib"]},
        ]}))
        for expected in ("ld 1267.0", "Show scroll bars", "region of the Mac"):
            self.assertIn(expected, lines)

    def test_glued_host_names(self):
        # Rust and Go binaries store strings back to back: a URL runs into the next text.
        hosts = profile.clean_hosts({
            "api.github.com": 2, "api.github.comunable": 1, "huggingface.co": 4, "huggingface.cofailed": 1,
            "registry.yarnpkg.comhttps": 1, "api.openai.comhttp": 1, "api.openai.com": 1, "example.community": 1,
        })
        self.assertEqual(sorted(hosts), ["api.github.com", "api.openai.com", "example.community", "huggingface.co", "registry.yarnpkg.com"])
        self.assertEqual(profile.AI_SERVICES["api.fireworks.ai"], "Fireworks AI")

    def test_build_path_filter(self):
        self.assertTrue(macho.is_build_path("/Users/someone/Projects/stats/Kit/helpers.swift"))
        self.assertTrue(macho.is_build_path("/private/tmp/rebild/DerivedData/SourcePackages/checkouts/x"))
        self.assertFalse(macho.is_build_path("/tmp/XXXXXX.png"))
        self.assertFalse(macho.is_build_path("/private/var/folders/"))

    def test_path_roots(self):
        roots = macho.path_roots(
            [
                "/Users/dev/Projects/stats/Kit/helpers.swift",
                "/Users/dev/Projects/stats/Modules/CPU/readers.swift",
                "/private/tmp/rebild/src/Stats/AppDelegate.swift",
            ]
        )
        self.assertIn("/Users/dev/Projects/stats/", roots)
        self.assertIn("/private/tmp/rebild/src/Stats/", roots)

    def test_verdict(self):
        self.assertEqual(compare._verdict([], 0), compare.IDENTICAL)
        self.assertEqual(compare._verdict(["metadata", "metadata"], 0), compare.EQUIVALENT)
        self.assertEqual(compare._verdict(["metadata", "code"], 0), compare.DIFFERENT)
        self.assertEqual(compare._verdict([], 1), compare.DIFFERENT)

    def test_is_macho_rejects_java_class(self):
        self.assertFalse(macho.is_macho(bytes.fromhex("cafebabe00000034")))
        self.assertTrue(macho.is_macho(bytes.fromhex("cafebabe00000002")))
        self.assertTrue(macho.is_macho(bytes.fromhex("cffaedfe0c000001")))

    def test_got_slot_choice(self):
        import struct as st

        def stub_slice(ldr_offset):
            imm12 = ldr_offset // 8
            words = [0xB0000010, 0xF9400000 | (imm12 << 10) | (16 << 5) | 16, 0xD61F0200]
            data = st.pack("<3I", *words)
            sl = macho.Slice(arch="arm64", file_offset=0, data=data)
            seg = macho.Segment("__TEXT", 0x100004000, 0x4000, 0, len(data))
            seg.sections.append(macho.Section("__TEXT", "__stubs", 0x100004000, len(data), 0, 0x80000408))
            sl.segments.append(seg)
            return sl

        a, b = stub_slice(0x358), stub_slice(0x350)
        self.assertEqual(macho._arm64_got_loads(a, a.sections[0]), {0: 0x100005358})
        regions = [{"name": "__TEXT,__stubs", "size": [12, 12], "moved": False}]
        same = {0x100005350: "libobjc/_objc_msgSend", 0x100005358: "libobjc/_objc_msgSend"}
        other = {0x100005350: "libobjc/_objc_release", 0x100005358: "libobjc/_objc_msgSend"}
        self.assertTrue(macho.got_slot_only(a, b, same, same, regions))
        self.assertFalse(macho.got_slot_only(a, b, other, other, regions))

    def test_count_differing_bytes(self):
        self.assertEqual(macho.count_differing_bytes(b"abcd", b"abcd"), 0)
        self.assertEqual(macho.count_differing_bytes(b"abcd", b"abXd"), 1)
        self.assertEqual(macho.count_differing_bytes(b"abcd", b"abcdef"), 2)


def _varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(b | 0x80)
            return bytes(out)
        out.append(b)


def encode_nib(objects, order=None) -> bytes:
    """Encode [(class, [(key, value)])] as a NIBArchive. A value ("ref", i) points to object i.

    order permutes the object table (object 0 stays the root) to mimic ibtool writing
    the same graph in another order.
    """
    import struct as st

    order = order or list(range(len(objects)))
    pos = {old: new for new, old in enumerate(order)}
    keys, classes = [], []
    for cls, vals in objects:
        if cls not in classes:
            classes.append(cls)
        for k, _v in vals:
            if k not in keys:
                keys.append(k)
    obj_blob, val_blob = bytearray(), bytearray()
    nvalues = 0
    for old in order:
        cls, vals = objects[old]
        obj_blob += _varint(classes.index(cls)) + _varint(nvalues) + _varint(len(vals))
        for k, v in vals:
            val_blob += _varint(keys.index(k))
            if isinstance(v, tuple):
                val_blob += bytes([10]) + st.pack("<I", pos[v[1]])
            elif isinstance(v, bool):
                val_blob += bytes([5 if v else 4])
            elif isinstance(v, int):
                val_blob += bytes([2]) + st.pack("<i", v)
            else:
                data = v.encode()
                val_blob += bytes([8]) + _varint(len(data)) + data
            nvalues += 1
    key_blob = b"".join(_varint(len(k)) + k.encode() for k in keys)
    cls_blob = b"".join(_varint(len(c) + 1) + _varint(0) + c.encode() + b"\0" for c in classes)
    base = 18 + 32
    offs = [base, base + len(obj_blob), base + len(obj_blob) + len(key_blob), base + len(obj_blob) + len(key_blob) + len(val_blob)]
    header = b"NIBArchive" + st.pack("<II", 1, 10)
    header += st.pack("<8I", len(objects), offs[0], len(keys), offs[1], nvalues, offs[2], len(classes), offs[3])
    return header + bytes(obj_blob) + key_blob + bytes(val_blob) + cls_blob


def png_bytes(pixels, width, height, filter_type=0, level=9) -> bytes:
    import struct as st
    import zlib

    def chunk(kind, body):
        return st.pack(">I", len(body)) + kind + body + st.pack(">I", zlib.crc32(kind + body))

    stride = width * 4
    rows = [bytearray(pixels[y * stride : (y + 1) * stride]) for y in range(height)]
    raw = bytearray()
    for y, row in enumerate(rows):
        if filter_type == 2:
            prev = rows[y - 1] if y else bytearray(stride)
            row = bytearray((row[i] - prev[i]) & 0xFF for i in range(stride))
        raw += bytes([filter_type]) + row
    return images.PNG_MAGIC + chunk(b"IHDR", st.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(raw), level)) + chunk(b"IEND", b"")


def icns_bytes(png: bytes) -> bytes:
    import struct as st

    body = b"ic07" + st.pack(">I", len(png) + 8) + png
    return b"icns" + st.pack(">I", len(body) + 8) + body


class Icons(unittest.TestCase):
    def test_same_pixels_other_encoding(self):
        px = bytes((x * 7 + y * 3 + c) & 0xFF for y in range(8) for x in range(8) for c in range(4))
        a, b = png_bytes(px, 8, 8, filter_type=0, level=9), png_bytes(px, 8, 8, filter_type=2, level=1)
        self.assertNotEqual(a, b)
        self.assertTrue(images.compare_png(a, b)["same_pixels"])
        self.assertTrue(images.compare_icns(icns_bytes(a), icns_bytes(b))["same_pixels"])

    def test_pixel_difference_is_measured(self):
        px = bytearray((x * 7 + y * 3 + c) & 0xFF for y in range(8) for x in range(8) for c in range(4))
        other = bytearray(px)
        other[40] = (other[40] + 3) & 0xFF
        r = images.compare_icns(icns_bytes(png_bytes(bytes(px), 8, 8)), icns_bytes(png_bytes(bytes(other), 8, 8)))
        self.assertFalse(r["same_pixels"])
        self.assertEqual(r["images"][0]["pixels_different"], 1)
        self.assertEqual(r["largest_difference"], 3)


class Nibs(unittest.TestCase):
    UUID_A = "DF30E0D9-E3F2-44F0-B428-96887DECAACA"
    UUID_B = "65D5C571-39ED-41AD-BB7B-96459469FFD8"

    def graph(self, uuid=UUID_A, width=480, connections=(3, 4)):
        return [
            ("NSObject", [("IB.objectdata", ("ref", 1))]),
            ("NSIBObjectData", [("NSRoot", ("ref", 2)), ("NSConnections", ("ref", 5))]),
            ("NSView", [("NSFrameSize", f"{{{width}, 270}}"), ("NSIdentifier", uuid)]),
            ("NSNibOutletConnector", [("NSLabel", "window")]),
            ("NSNibControlConnector", [("NSLabel", "close:")]),
            ("NSMutableArray", [("UINibEncoderEmptyKey", ("ref", c)) for c in connections]),
        ]

    def test_parse_roundtrip(self):
        keys, classes, values, objects = nib.parse(encode_nib(self.graph()))
        self.assertIn(b"NSIBObjectData", classes)
        self.assertEqual(len(objects), 6)

    def test_reordered_table_is_same_graph(self):
        a = encode_nib(self.graph())
        b = encode_nib(self.graph(), order=[0, 1, 4, 3, 2, 5])
        self.assertNotEqual(a, b)
        self.assertTrue(nib.explain(a, b)["same_graph"])

    def test_uuid_only(self):
        ex = nib.explain(encode_nib(self.graph()), encode_nib(self.graph(uuid=self.UUID_B)))
        self.assertFalse(ex["same_graph"])
        self.assertTrue(ex["same_after_masking_uuids"])

    def test_connection_order(self):
        ex = nib.explain(encode_nib(self.graph()), encode_nib(self.graph(uuid=self.UUID_B, connections=(4, 3))))
        self.assertTrue(ex["same_after_masking_uuids"])
        self.assertIn("different order", ex["note"])

    def test_real_change(self):
        ex = nib.explain(encode_nib(self.graph()), encode_nib(self.graph(width=463)))
        self.assertFalse(ex["same_after_masking_uuids"])
        self.assertIn("463", ex["first_difference"][1])
        # 480 against 463: the width of a scroll bar, a preference of the build machine.
        self.assertEqual(ex["hints"], ["scroll-bars"])
        self.assertEqual(nib.explain(encode_nib(self.graph()), encode_nib(self.graph(width=400)))["hints"], [])

    def test_build_machine_settings_are_hinted(self):
        def formatter(decimal: str, grouping: str, corner: bool = False):
            g = self.graph()
            g[2][1].extend([("NSDecimal", ("ref", 6)), ("NSGrouping", ("ref", 7))] + ([("NSCornerView", ("ref", 8))] if corner else []))
            return g + [("NSString", [("NS.bytes", decimal)]), ("NSString", [("NS.bytes", grouping)]), ("_NSCornerView", [("NSvFlags", 256)])]

        point, comma = encode_nib(formatter(".", ",")), encode_nib(formatter(",", "."))
        self.assertEqual(nib.explain(point, comma)["hints"], ["locale"])
        self.assertEqual(nib.explain(point, encode_nib(formatter(".", ",", corner=True)))["hints"], ["scroll-bars"])


@unittest.skipUnless(HAVE_CLANG, "needs clang on macOS")
class MachO(Tmp):
    def test_parse_universal(self):
        exe = compile_c(self.tmp / "a.out")
        slices = macho.parse_file(exe)
        self.assertEqual(sorted(s.arch for s in slices), ["arm64", "x86_64"])
        for s in slices:
            self.assertIsNotNone(s.uuid)
            self.assertEqual(s.build_version["platform"], "macOS")
            self.assertEqual(s.build_version["minos"], "13.0")
            names = {sec.name for sec in s.sections}
            self.assertIn("__TEXT,__text", names)
            self.assertIn("__TEXT,__cstring", names)
            self.assertIsNone(s.code_signature)

    def test_same_source_same_path_is_identical(self):
        a = compile_c(self.tmp / "a.out", src_dir=self.tmp / "src")
        b = compile_c(self.tmp / "b.out", src_dir=self.tmp / "src")
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_string_change_is_code(self):
        a = macho.parse_file(compile_c(self.tmp / "a.out", "hello", src_dir=self.tmp / "src"))
        b = macho.parse_file(compile_c(self.tmp / "b.out", "HELLO", src_dir=self.tmp / "src"))
        for sa, sb in zip(a, b):
            d = macho.diff_slices(sa, sb)
            self.assertFalse(d["identical"])
            self.assertFalse(d["metadata_only"])
            self.assertIn("__TEXT,__cstring", [r["name"] for r in d["regions"]])

    def test_sdk_change_is_metadata_only(self):
        a = macho.parse_file(compile_c(self.tmp / "a.out", src_dir=self.tmp / "src", sdk="14.0"))
        b = macho.parse_file(compile_c(self.tmp / "b.out", src_dir=self.tmp / "src", sdk="15.0"))
        for sa, sb in zip(a, b):
            d = macho.diff_slices(sa, sb)
            self.assertFalse(d["identical"])
            self.assertTrue(d["metadata_only"], d)
            self.assertEqual(d["build_version"][0]["sdk"], "14.0")
            self.assertEqual(d["build_version"][1]["sdk"], "15.0")

    def test_linker_signature_moves_arm64_code(self):
        # The reason rebild lets Xcode sign ad hoc instead of CODE_SIGNING_ALLOWED=NO.
        a = {s.arch: s for s in macho.parse_file(compile_c(self.tmp / "a.out", src_dir=self.tmp / "src", sign=True))}
        b = {s.arch: s for s in macho.parse_file(compile_c(self.tmp / "b.out", src_dir=self.tmp / "src", sign=False))}
        self.assertIsNotNone(a["arm64"].code_signature)
        self.assertIsNone(b["arm64"].code_signature)
        text_a = [s for s in a["arm64"].sections if s.name == "__TEXT,__text"][0]
        text_b = [s for s in b["arm64"].sections if s.name == "__TEXT,__text"][0]
        self.assertEqual(text_a.offset - text_b.offset, 16)

    def test_same_length_paths_are_build_path_only(self):
        a = macho.parse_file(compile_c(self.tmp / "a.out", src_dir=self.tmp / "one-aaaa"))
        b = macho.parse_file(compile_c(self.tmp / "b.out", src_dir=self.tmp / "two-bbbb"))
        for sa, sb in zip(a, b):
            d = macho.diff_slices(sa, sb)
            self.assertTrue(d["paths_differ"])
            self.assertTrue(d["paths_only"], d)

    def test_path_length_immediate(self):
        # Like Swift's swift_isEscapingClosureAtFileLocation: only the path length reaches the code.
        src = (
            "#include <stdio.h>\n"
            "__attribute__((noinline)) void report(int a, int b, unsigned long n) { printf(\"%d %d %lu\\n\", a, b, n); }\n"
            "int main(void) { report(1, 2, sizeof(__FILE__)); return 0; }\n"
        )
        outs = []
        for d in ("short", "a-much-longer-dir"):
            sd = self.tmp / d
            sd.mkdir()
            (sd / "main.c").write_text(src)
            subprocess.run(["clang", "-c", "-O2", "-arch", "x86_64", str(sd / "main.c"), "-o", str(sd / "main.o")], check=True)
            subprocess.run(["clang", "-arch", "x86_64", str(sd / "main.o"), "-o", str(sd / "linked"), "-Wl,-S", "-Wl,-no_adhoc_codesign"], check=True)
            outs.append(macho.parse_file(sd / "linked")[0])
        d = macho.diff_slices(outs[0], outs[1])
        delta = len("short") - len("a-much-longer-dir")
        self.assertEqual(d["edx_immediates"]["deltas"], [delta])

    def test_build_path_leaks(self):
        a = macho.parse_file(compile_c(self.tmp / "a.out", src_dir=self.tmp / "one"))
        b = macho.parse_file(compile_c(self.tmp / "b.out", src_dir=self.tmp / "a-longer-two"))
        self.assertTrue(any(p.endswith("one/main.c") for p in a[0].leaked_paths()))
        d = macho.diff_slices(a[0], b[0])
        self.assertTrue(d["paths_differ"])
        self.assertFalse(d["metadata_only"])


@unittest.skipUnless(HAVE_CLANG and shutil.which("codesign"), "needs clang and codesign")
class Bundles(Tmp):
    def _pair(self, info_b=None, resources_b=None, sdk_b=None, message_b="hello"):
        # Both unsigned by the linker, as Xcode links when it signs afterwards.
        exe_a = compile_c(self.tmp / "bin" / "a", src_dir=self.tmp / "src")
        exe_b = compile_c(self.tmp / "bin" / "b", message=message_b, src_dir=self.tmp / "src", sdk=sdk_b)
        a = make_app(self.tmp / "A", exe=exe_a)
        b = make_app(self.tmp / "B", exe=exe_b, info=info_b, resources=resources_b)
        return a, b

    def _sign_and_staple(self, app: Path):
        subprocess.run(["codesign", "-s", "-", "--force", "--timestamp=none", str(app)], check=True, stderr=subprocess.DEVNULL)
        (app / "Contents" / "CodeResources").write_bytes(b"fake notarization ticket")
        (app / "Contents" / "embedded.provisionprofile").write_bytes(b"fake profile")

    def test_identical_after_removing_signature(self):
        a, b = self._pair()
        self._sign_and_staple(a)
        r = compare.compare(str(a), str(b), labels=("release", "rebuild"))
        self.assertEqual(r["verdict"], compare.IDENTICAL, json.dumps(r["files"], default=str))
        removed = r["normalization"]["release"]["files_removed"]
        self.assertIn("Contents/_CodeSignature/", removed)
        self.assertIn("Contents/CodeResources", removed)
        self.assertIn("Contents/embedded.provisionprofile", removed)
        self.assertGreaterEqual(r["normalization"]["release"]["signatures_removed"], 1)

    def test_toolchain_keys_only_is_equivalent(self):
        a, b = self._pair(info_b={"DTXcodeBuild": "27A9275", "BuildMachineOSBuild": "26A434"})
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.EQUIVALENT)
        self.assertEqual(r["causes"][0]["id"], "toolchain")
        self.assertEqual(r["causes"][0]["evidence"]["DTXcodeBuild"], ["27B52", "27A9275"])

    def test_toolchain_string_in_resource_is_metadata(self):
        exe_a = compile_c(self.tmp / "bin" / "a", src_dir=self.tmp / "src")
        a = make_app(self.tmp / "A", exe=exe_a, resources={"version.json": '{"toolsVersion": "27B52"}'})
        b = make_app(self.tmp / "B", exe=exe_a, info={"DTXcodeBuild": "27B5028f"}, resources={"version.json": '{"toolsVersion": "27B5028f"}'})
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.EQUIVALENT, json.dumps(r["files"], default=str))
        f = [f for f in r["files"] if f["path"].endswith("version.json")][0]
        self.assertEqual(f["category"], compare.CAT_METADATA)

    def test_sdk_in_binary_only_is_equivalent(self):
        a, b = self._pair(info_b={"DTSDKBuild": "26A425"}, sdk_b="15.0")
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.EQUIVALENT, json.dumps(r["files"], default=str))
        self.assertIn("macho-metadata", [c["id"] for c in r["causes"]])
        # Equivalent is not identical: the bytes that differ are counted, by what they are.
        mb = r["summary"]["macho_bytes"]
        self.assertGreater(mb["build-version"], 0)
        self.assertEqual(mb["total"], mb["uuid"] + mb["build-version"])
        self.assertEqual((mb["build-path"], mb["other"], mb["slices_of_another_size"]), (0, 0, 0))
        self.assertEqual(r["summary"]["other_files_by_category"], {"metadata": 1})
        self.assertIn("not identical", "\n".join(report.compare_md(r)))
        # The SDK that linked each side is named, also for apps without Xcode's Info.plist keys.
        evidence = next(c["evidence"] for c in r["causes"] if c["id"] == "toolchain")
        self.assertIn("SDK 15.0", evidence["linked arm64"][1])

    def test_build_number_is_different(self):
        a, b = self._pair(info_b={"CFBundleVersion": "2", "GitCommitSHA": "c5ec1337"})
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.DIFFERENT)
        cause = [c for c in r["causes"] if c["id"] == "info-plist"][0]
        self.assertEqual(cause["evidence"]["CFBundleVersion"], ["1", "2"])
        self.assertEqual(cause["evidence"]["GitCommitSHA"], ["<absent>", "c5ec1337"])

    def test_same_length_build_path_is_equivalent(self):
        exe_a = compile_c(self.tmp / "bin" / "a", src_dir=self.tmp / "build-one")
        exe_b = compile_c(self.tmp / "bin" / "b", src_dir=self.tmp / "build-two")
        a = make_app(self.tmp / "A", exe=exe_a)
        b = make_app(self.tmp / "B", exe=exe_b)
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.EQUIVALENT, json.dumps(r["files"], default=str))
        self.assertIn("build-path-strings", [c["id"] for c in r["causes"]])
        self.assertIn("build-path", [c["id"] for c in r["causes"]])
        # "build-one" against "build-two": three letters, in both architectures.
        mb = r["summary"]["macho_bytes"]
        self.assertEqual((mb["build-path"], mb["other"]), (6, 0))
        self.assertEqual(mb["total"], mb["uuid"] + mb["build-path"])

    def test_code_and_resources_and_extra_files(self):
        a, b = self._pair(message_b="HELLO", resources_b={"hello.txt": "changed\n", "extra.txt": "x"})
        r = compare.compare(str(a), str(b))
        self.assertEqual(r["verdict"], compare.DIFFERENT)
        ids = [c["id"] for c in r["causes"]]
        for expected in ("files", "code", "resources"):
            self.assertIn(expected, ids)
        self.assertEqual(r["only_b"], ["Contents/Resources/extra.txt"])
        exe = [f for f in r["files"] if f["path"] == "Contents/MacOS/Demo"][0]
        self.assertEqual(exe["category"], compare.CAT_CODE)

    def test_zip_and_dmg_inputs(self):
        a, _b = self._pair()
        self._sign_and_staple(a)
        z = self.tmp / "Demo.zip"
        subprocess.run(["ditto", "-c", "-k", "--keepParent", str(a), str(z)], check=True)
        info = bundle.inspect(str(z))
        self.assertEqual(info["input"]["container"], "zip")
        self.assertTrue(info["notarization_ticket"])
        self.assertEqual(sorted(info["archs"]), ["arm64", "x86_64"])
        if shutil.which("hdiutil"):
            dmg = self.tmp / "Demo.dmg"
            r = subprocess.run(
                ["hdiutil", "create", "-quiet", "-srcfolder", str(a), "-volname", "Demo", "-format", "UDZO", str(dmg)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if r.returncode == 0:
                r2 = compare.compare(str(dmg), str(z))
                self.assertEqual(r2["verdict"], compare.IDENTICAL)
                self.assertEqual(r2["a"]["input"]["container"], "dmg")

    def test_cli_exit_codes_and_json(self):
        a, b = self._pair()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["compare", str(a), str(b), "--json", "--labels", "x,y"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["labels"], ["x", "y"])
        a2, b2 = self._pair(message_b="HELLO") if False else (a, b)
        (b2 / "Contents" / "Resources" / "hello.txt").write_text("changed\n")
        md_dir = self.tmp / "report"
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["compare", str(a2), str(b2), "--out", str(md_dir)])
        self.assertEqual(code, 1)
        self.assertIn("**Verdict: different", (md_dir / "compare.md").read_text())


BUILD_SH = r"""#!/bin/sh
# A tiny non-Xcode build: compile, then assemble the bundle by hand.
set -e
mkdir -p out/Demo.app/Contents/MacOS
clang -c -O2 -DMESSAGE='"recipe"' main.c -o main.o -arch arm64 -arch x86_64
clang main.o -o out/Demo.app/Contents/MacOS/Demo -Wl,-S -Wl,-reproducible -arch arm64 -arch x86_64
cp Info.plist out/Demo.app/Contents/Info.plist
"""


@unittest.skipUnless(HAVE_CLANG and shutil.which("codesign"), "needs clang and codesign")
class Recipes(Tmp):
    def _source(self, toolchain=None) -> Path:
        src = self.tmp / "src"
        src.mkdir()
        (src / "main.c").write_text(C_SOURCE)
        (src / "build.sh").write_text(BUILD_SH)
        with open(src / "Info.plist", "wb") as f:
            plistlib.dump({"CFBundleExecutable": "Demo", "CFBundleIdentifier": "org.example.demo", "CFBundleVersion": "1"}, f)
        recipe = {"commands": ["sh build.sh"], "app": "out/*.app", "env": {"ZERO_AR_DATE": "1"}}
        if toolchain:
            recipe["toolchain"] = toolchain
        (src / "rebild.json").write_text(json.dumps(recipe))
        return src

    def test_recipe_build_and_twice(self):
        src = self._source(toolchain=[{"command": "echo 1.0", "expect": "2.0"}])
        work = str(self.tmp / "work")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["twice", str(src), "--workdir", work, "--out", str(self.tmp / "twice"), "--json"])
        data = json.loads(out.getvalue())
        self.assertTrue(all(b.get("app") for b in data["builds"]), data["builds"])
        self.assertEqual(data["builds"][0]["toolchain_checks"][0]["ok"], False)
        self.assertEqual(data["pairs"]["same path (run 1 vs run 2)"]["verdict"], compare.IDENTICAL)
        self.assertIn(code, (0, 1))
        # Nothing heavy is left behind: no work directory, no app copies, only the reports.
        self.assertFalse(Path(work).exists())
        self.assertFalse(Path(work + "-elsewhere").exists())
        for run in ("run1", "run2", "run3"):
            self.assertTrue((self.tmp / "twice" / run / "build.json").is_file())
            self.assertFalse((self.tmp / "twice" / run / "Demo.app").exists())

    def test_build_refuses_a_full_disk_and_can_keep_its_workdir(self):
        src = self._source()
        with self.assertRaises(SystemExit):
            main(["build", str(src), "--out", str(self.tmp / "o"), "--workdir", str(self.tmp / "w"), "--min-free-gb", "100000000"])
        self.assertFalse((self.tmp / "w").exists())
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["build", str(src), "--out", str(self.tmp / "o"), "--workdir", str(self.tmp / "w"), "--keep-workdir"])
        self.assertEqual(code, 0)
        self.assertTrue((self.tmp / "o" / "Demo.app").is_dir())
        # Compilers were told to use a temporary folder inside the work directory.
        self.assertTrue((self.tmp / "w" / "tmp").is_dir())

    def test_recipe_needs_app(self):
        src = self.tmp / "bad"
        src.mkdir()
        (src / "rebild.json").write_text(json.dumps({"commands": ["true"]}))
        with self.assertRaises(SystemExit):
            main(["build", str(src), "--out", str(self.tmp / "o"), "--workdir", str(self.tmp / "w")])

    def test_no_scheme_no_recipe(self):
        src = self.tmp / "empty"
        src.mkdir()
        with self.assertRaises(SystemExit):
            main(["build", str(src), "--out", str(self.tmp / "o"), "--workdir", str(self.tmp / "w")])


def gguf_bytes(name: str) -> bytes:
    import struct as st

    def s(x: str) -> bytes:
        return st.pack("<Q", len(x)) + x.encode()

    kvs = s("general.name") + st.pack("<I", 8) + s(name)
    kvs += s("tokenizer.ggml.tokens") + st.pack("<IIQ", 9, 8, 2) + s("a") + s("b")
    kvs += s("general.architecture") + st.pack("<I", 8) + s("llama")
    return b"GGUF" + st.pack("<IQQ", 3, 0, 3) + kvs + b"\0" * 64


@unittest.skipUnless(HAVE_CLANG and shutil.which("codesign"), "needs clang and codesign")
class Changes(Tmp):
    def _versions(self):
        exe1 = compile_c(self.tmp / "bin" / "v1", message="https://updates.example.org/feed", src_dir=self.tmp / "src")
        exe2 = compile_c(
            self.tmp / "bin" / "v2",
            message="https://updates.example.org/feed https://telemetry.example.net/x https://api.openai.com/v1/chat",
            src_dir=self.tmp / "src",
        )
        v1 = make_app(self.tmp / "v1", exe=exe1)
        v2 = make_app(self.tmp / "v2", exe=exe2, info={"CFBundleShortVersionString": "2.0", "NSMicrophoneUsageDescription": "To record notes"})
        (v2 / "Contents" / "Resources" / "tiny.gguf").write_bytes(gguf_bytes("tiny-test-model"))
        helper = v2 / "Contents" / "Library" / "LoginItems" / "Helper.app" / "Contents"
        (helper / "MacOS").mkdir(parents=True)
        shutil.copy2(exe1, helper / "MacOS" / "Helper")
        with open(helper / "Info.plist", "wb") as f:
            plistlib.dump({"CFBundleIdentifier": "org.example.helper", "CFBundleExecutable": "Helper"}, f)
        subprocess.run(["codesign", "-s", "-", "--force", "--timestamp=none", str(helper.parent)], check=True, stderr=subprocess.DEVNULL)
        ent = self.tmp / "ent.plist"
        with open(ent, "wb") as f:
            plistlib.dump({"com.apple.security.device.audio-input": True}, f)
        for app, extra in ((v1, []), (v2, ["--entitlements", str(ent)])):
            subprocess.run(["codesign", "-s", "-", "--force", "--timestamp=none"] + extra + [str(app)], check=True, stderr=subprocess.DEVNULL)
        return v1, v2

    def test_changes_lists_facts(self):
        v1, v2 = self._versions()
        r = changes.changes(str(v1), str(v2))
        whats = " | ".join(f"{i['kind']} {i['what']}" for i in r["items"] if i["notable"])
        for expected in (
            "added entitlement com.apple.security.device.audio-input",
            "added asks for microphone",
            "added login item: Helper.app",
            "added host: telemetry.example.net",
            "added model file Contents/Resources/tiny.gguf",
            "added names the AI service: api.openai.com (OpenAI)",
        ):
            self.assertIn(expected, whats)
        self.assertNotIn("updates.example.org", whats)
        model = r["new"]["ai"]["models"][0]
        self.assertEqual(model["metadata"]["name"], "tiny-test-model")
        self.assertEqual(model["metadata"]["architecture"], "llama")
        text = "\n".join(explain.explain_md(explain.explain(r)))
        self.assertIn("worth reading", text)
        self.assertIn("use the microphone", " ".join(i["detail"] for i in r["items"]))
        added = next(i for i in r["items"] if i["what"] == "files added")
        self.assertIn("Contents/Resources/tiny.gguf", added["detail"])
        same = changes.changes(str(v1), str(v1))
        self.assertEqual(same["notable"], 0)
        self.assertIn("changes nothing", explain.explain(same)["text"])

    def test_model_published_hash(self):
        _v1, v2 = self._versions()
        p = profile.profile(str(v2))
        digest = p["ai"]["models"][0]["sha256"]
        listing = json.dumps([{"path": "tiny.gguf", "lfs": {"oid": digest}}, {"path": "README.md"}]).encode()
        checked = profile.check_models(p["ai"]["models"], ["org/tiny"], fetch=lambda url: listing)
        self.assertEqual(checked[0]["published_as"], "org/tiny/tiny.gguf")
        other = profile.check_models(p["ai"]["models"], ["org/other"], fetch=lambda url: b"[]")
        self.assertIsNone(other[0]["published_as"])

    def test_explain_with_a_model_command(self):
        v1, _v2 = self._versions()
        r = compare.compare(str(v1), str(v1))
        r["command"] = "compare"
        script = self.tmp / "model.sh"
        script.write_text("#!/bin/sh\ncat > /dev/null\necho 'Le due copie sono uguali. Extra 98765.'\n")
        e = explain.explain(r, llm_command=f"/bin/sh {script}", language="Italian")
        self.assertIn("exactly the same", e["text"])
        self.assertEqual(e["model"]["numbers_not_in_report"], ["98765"])
        self.assertIn("rewritten by a language model", "\n".join(explain.explain_md(e)))


class Recipes2(Tmp):
    SCHEME = """<?xml version="1.0"?><Scheme><BuildAction><BuildActionEntries>
<BuildActionEntry buildForArchiving="YES"><BuildableReference BuildableName="App.app" BlueprintName="App"/></BuildActionEntry>
</BuildActionEntries></BuildAction><ArchiveAction buildConfiguration="Release"/></Scheme>"""
    WORKFLOW = """jobs:
  release:
    runs-on: macos-15
    steps:
      - uses: actions/checkout@v4
      - uses: someorg/ci/actions/build@abc123
      - run: |
          xcodebuild -scheme App -configuration Release-Direct archive \\
            -archivePath build/App.xcarchive MY_FLAG=1 CODE_SIGN_IDENTITY="Developer ID Application"
        env:
          CERT: ${{ secrets.APPLE_CERT }}
          DSN: ${{ secrets.SENTRY_DSN }}
"""
    PBX = """\t\tAAAA /* Stamp */ = {
\t\t\tisa = PBXShellScriptBuildPhase;
\t\t\tshellScript = "SHA=$(git -C \\"$SRCROOT\\" rev-parse --short HEAD)\\n";
\t\t};
"""

    def test_xcode_proposal_and_findings(self):
        src = self.tmp / "src"
        (src / "App.xcodeproj" / "xcshareddata" / "xcschemes").mkdir(parents=True)
        (src / "App.xcodeproj" / "xcshareddata" / "xcschemes" / "App.xcscheme").write_text(self.SCHEME)
        (src / "App.xcodeproj" / "project.pbxproj").write_text(self.PBX)
        (src / ".github" / "workflows").mkdir(parents=True)
        (src / ".github" / "workflows" / "release.yml").write_text(self.WORKFLOW)
        p = recipe.propose(str(src), release={"toolchain": {"DTXcodeBuild": "27B52"}})
        self.assertEqual(p["recipe"]["xcodebuild"], {"scheme": "App", "configuration": "Release-Direct", "settings": ["MY_FLAG=1"]})
        self.assertEqual(p["recipe"]["toolchain"][0]["expect"], "Build version 27B52")
        kinds = {f["kind"]: f["text"] for f in p["findings"]}
        for k in ("external-step", "secrets", "signing", "build-script"):
            self.assertIn(k, kinds)
        self.assertIn("SENTRY_DSN", kinds["secrets"])
        self.assertNotIn("APPLE_CERT", kinds["secrets"])
        self.assertIn("reads git", kinds["build-script"])
        self.assertEqual(recipe.validate(p["recipe"]), [])
        self.assertIn("Proposed rebild.json", "\n".join(recipe.recipe_md(p)))

    def test_project_in_a_subfolder_makefile_and_old_deployment_target(self):
        src = self.tmp / "src"
        proj = src / "App" / "App.xcodeproj"
        (proj / "xcshareddata" / "xcschemes").mkdir(parents=True)
        (proj / "xcshareddata" / "xcschemes" / "App.xcscheme").write_text(self.SCHEME)
        (proj / "project.pbxproj").write_text(
            "isa = XCRemoteSwiftPackageReference;\n\t\t\t\tbranch = main;\n\t\t\t\tkind = branch;\n"
            "MACOSX_DEPLOYMENT_TARGET = 10.15;\nMACOSX_DEPLOYMENT_TARGET = 11.0;\n"
        )
        (src / "app.xcworkspace").mkdir()
        (src / "app.xcworkspace" / "contents.xcworkspacedata").write_text('<Workspace version="1.0"><FileRef location="group:App/App.xcodeproj"/></Workspace>')
        (src / "Makefile").write_text(
            "VERSION_FLAGS := CURRENT_PROJECT_VERSION=$(BUILD_NUMBER) MARKETING_VERSION=$(V)\n"
            "archive-debug:\n\txcodebuild -scheme App -configuration Debug archive -archivePath a.xcarchive\n\n"
            "archive-release:\n\txcodebuild -clonedSourcePackagesDirPath SourcePackages -scheme App archive -archivePath a.xcarchive -configuration Release-Direct $(VERSION_FLAGS)\n"
        )
        (src / ".github" / "workflows").mkdir(parents=True)
        (src / ".github" / "workflows" / "release.yml").write_text("jobs:\n  r:\n    steps:\n      - run: make archive-release MARKETING_VERSION=1\n")
        release = {"toolchain": {"DTXcodeBuild": "27B52"}, "version": "1.2", "build": "345", "built": "2026-11-29T15:00:22Z"}
        p = recipe.propose(str(src), release=release, sdk_minimum="12.0")
        self.assertEqual(p["recipe"]["xcodebuild"], {
            "scheme": "App", "configuration": "Release-Direct", "args": ["-clonedSourcePackagesDirPath", "SourcePackages"],
            "settings": ["CURRENT_PROJECT_VERSION=345", "MARKETING_VERSION=1.2"], "workspace": "app.xcworkspace",
            "resolve_packages": True, "packages_before": "2026-11-29T15:00:22Z",
        })
        texts = " | ".join(f["text"] for f in p["findings"])
        for expected in ("no Package.resolved", "follow a branch (main)", "targets macOS 10.15", "$(VERSION_FLAGS)", "taken from the release (1.2, 345)"):
            self.assertIn(expected, texts)
        self.assertEqual(build.XCODEBUILD_KEYS >= set(p["recipe"]["xcodebuild"]), True)

    def test_release_made_with_xcodebuild_build(self):
        src = self.tmp / "src"
        proj = src / "app.xcodeproj"
        (proj / "xcshareddata" / "xcschemes").mkdir(parents=True)
        for name in ("Debug", "Release"):
            (proj / "xcshareddata" / "xcschemes" / f"{name}.xcscheme").write_text(self.SCHEME)
        (proj / "project.pbxproj").write_text("MACOSX_DEPLOYMENT_TARGET = 13.0;\n")
        (src / "scripts").mkdir()
        (src / "scripts" / "build_app.sh").write_text("set -o pipefail && xcodebuild -project app.xcodeproj -scheme Release -derivedDataPath DerivedData | xcbeautify\n")
        (src / "scripts" / "run_tests.sh").write_text("xcodebuild test -project app.xcodeproj -scheme Debug\nxcodebuild -scheme Debug -showBuildSettings\n")
        p = recipe.propose(str(src), sdk_minimum="12.0")
        self.assertEqual(p["recipe"]["xcodebuild"], {"scheme": "Release", "action": "build"})
        # Without a release script, the published app says which scheme: its name, plus a component it ships.
        (src / "scripts" / "build_app.sh").unlink()
        for name in ("App-Sparkle", "App", "Helper"):
            (proj / "xcshareddata" / "xcschemes" / f"{name}.xcscheme").write_text(self.SCHEME)
        release = {"name": "App.app", "nested_bundles": [{"path": "Contents/Frameworks/Sparkle.framework"}]}
        self.assertEqual(recipe.propose(str(src), release, sdk_minimum="12.0")["recipe"]["xcodebuild"]["scheme"], "App-Sparkle")
        self.assertEqual(recipe.propose(str(src), {"name": "App.app"}, sdk_minimum="12.0")["recipe"]["xcodebuild"]["scheme"], "App")
        (proj / "project.pbxproj").write_text("MACOSX_DEPLOYMENT_TARGET = 10.13;\nMACOSX_DEPLOYMENT_TARGET = \"$(RECOMMENDED_MACOSX_DEPLOYMENT_TARGET)\";\n")
        self.assertNotIn("targets macOS", str(recipe.propose(str(src), sdk_minimum="12.0")["findings"]))
        self.assertIn("not `archive`", " | ".join(f["text"] for f in p["findings"]))

    def test_tauri_proposal_reads_the_release_and_the_workflow(self):
        src = self.tmp / "tauri"
        (src / "src-tauri").mkdir(parents=True)
        (src / "web").mkdir()
        (src / ".github" / "workflows").mkdir(parents=True)
        (src / "package.json").write_text(json.dumps({"devDependencies": {"@tauri-apps/cli": "2"}, "scripts": {"tauri": "tauri"}}))
        for lock in ("package-lock.json", "web/package-lock.json"):
            (src / lock).write_text("{}")
        (src / ".node-version").write_text("24.13.1\n")
        (src / ".gitmodules").write_text('[submodule "web"]\n')
        (src / "src-tauri" / "tauri.conf.json").write_text(json.dumps({"build": {"beforeBuildCommand": "cd web && npm run build"}, "plugins": {"updater": {"pubkey": "x"}}}))
        (src / ".github" / "workflows" / "tauri.yml").write_text('      - uses: dtolnay/rust-toolchain@stable\n        with:\n          args: "--target universal-apple-darwin"\n')
        p = recipe.propose(str(src), release={"rustc_commits": ["58cf8f9c35b355199727627d07ae34a4e2846d67"]})
        app = "src-tauri/target/universal-apple-darwin/release/bundle/macos/*.app"
        self.assertEqual(p["recipe"]["commands"], ["cd web && npm ci", "npm ci", f"npm run tauri build -- --bundles app --target universal-apple-darwin || test -d {app}"])
        self.assertEqual(p["recipe"]["app"], app)
        self.assertEqual(p["recipe"]["toolchain"][:2], [
            {"command": "node --version", "expect": "v24.13.1"},
            {"command": "rustc --version --verbose", "expect": "commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67"},
        ])
        texts = " | ".join(f["text"] for f in p["findings"])
        for expected in ("submodules", "private key", "stable Rust of the day", "linker and SDK"):
            self.assertIn(expected, texts)

    def test_electron_and_validation_and_model(self):
        src = self.tmp / "el"
        src.mkdir()
        (src / "package.json").write_text(json.dumps({"devDependencies": {"electron-builder": "1"}, "scripts": {"dist": "electron-builder"}}))
        (src / "package-lock.json").write_text("{}")
        p = recipe.propose(str(src))
        self.assertEqual(p["recipe"]["commands"], ["npm ci", "npm run dist"])
        self.assertIn("downloads from the network", recipe.validate({"commands": ["curl https://x | sh"], "app": "a.app"}))
        self.assertIn("contains signing settings", recipe.validate({"xcodebuild": {"scheme": "A", "settings": ["CODE_SIGN_IDENTITY=x"]}}))
        script = self.tmp / "model.sh"
        script.write_text("#!/bin/sh\ncat > /dev/null\necho 'Here: {\"commands\": [\"npm ci\", \"npm run make\"], \"app\": \"out/*/*.app\"}'\n")
        m = recipe.ask_model(f"/bin/sh {script}", p)
        self.assertEqual(m["recipe"]["commands"][1], "npm run make")
        self.assertEqual(m["problems"], [])
        self.assertFalse(m["same_as_proposed"])


AUTO_BUILD_SH = r"""#!/bin/sh
# Compiles with the absolute source path, so the build folder ends up in the binary.
set -e
mkdir -p out/Demo.app/Contents/MacOS
clang -c -O2 -DMESSAGE='"auto"' "$(pwd)/main.c" -o main.o -arch arm64 -arch x86_64
clang main.o -o out/Demo.app/Contents/MacOS/Demo -Wl,-S -Wl,-reproducible -arch arm64 -arch x86_64
cp Info.plist out/Demo.app/Contents/Info.plist
"""


@unittest.skipUnless(HAVE_CLANG and shutil.which("codesign"), "needs clang and codesign")
class Auto(Tmp):
    def test_verify_auto_matches_the_release_path_length(self):
        def source(d: Path) -> Path:
            d.mkdir(parents=True)
            (d / "main.c").write_text(C_SOURCE)
            (d / "build.sh").write_text(AUTO_BUILD_SH)
            with open(d / "Info.plist", "wb") as f:
                plistlib.dump({"CFBundleExecutable": "Demo", "CFBundleIdentifier": "org.example.demo", "CFBundleVersion": "1"}, f)
            (d / "rebild.json").write_text(json.dumps({"commands": ["sh build.sh"], "app": "out/*.app"}))
            return d

        # The "release": built by the maintainer in a folder with a long name.
        rel_dir = source(self.tmp / ("release-build-" + "x" * 20) / "src")
        subprocess.run(["/bin/sh", "build.sh"], cwd=str(rel_dir), env=dict(os.environ, PWD=str(rel_dir)), check=True)
        release = self.tmp / "published" / "Demo.app"
        release.parent.mkdir()
        shutil.copytree(rel_dir / "out" / "Demo.app", release)
        src = source(self.tmp / "checkout")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["verify", str(release), str(src), "--workdir", str(self.tmp / "work"), "--auto", "--out", str(self.tmp / "report"), "--json"])
        data = json.loads(out.getvalue())
        self.assertEqual(data["attempts"][0]["verdict"], compare.DIFFERENT)
        self.assertEqual(data["verdict"], compare.EQUIVALENT, json.dumps(data["compare"]["files"], default=str)[:2000])
        self.assertEqual(code, 0)
        self.assertEqual(len(data["build"]["source_root"]), len(str(rel_dir)) + 1)
        # One rebuilt copy is kept, the one the verdict is about.
        self.assertFalse((self.tmp / "report" / "rebuild" / "Demo.app").exists())
        self.assertTrue((self.tmp / "report" / "rebuild-matched" / "Demo.app").is_dir())


@unittest.skipUnless(shutil.which("git"), "needs git")
class Pins(Tmp):
    def _repo(self, name: str):
        repo = self.tmp / "checkouts" / name
        repo.mkdir(parents=True)

        def git(*args, when=None):
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.org")
            if when:
                env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{when} +0000"
            return subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"] + list(args), env=env, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()

        git("init", "-q", "-b", "main")
        revs = []
        for i, when in enumerate((1700001000, 1700002000, 1700003000)):
            (repo / "f.txt").write_text(str(i))
            git("add", "f.txt")
            git("commit", "-q", "-m", f"c{i}", when=when)
            revs.append(git("rev-parse", "HEAD"))
            git("tag", f"1.{i}.0")
        return revs

    def test_pins_move_back_to_a_date(self):
        from rebild import build

        yams = self._repo("Yams")
        fire = self._repo("Alamofire")
        old = self._repo("Old")
        pins = [
            {"identity": "yams", "location": "https://example.org/x/Yams.git", "state": {"branch": "main", "revision": yams[2]}},
            {"identity": "alamofire", "location": "https://example.org/x/Alamofire", "state": {"version": "1.2.0", "revision": fire[2]}},
            {"identity": "old", "location": "https://example.org/x/Old", "state": {"version": "1.0.0", "revision": old[0]}},
        ]
        changes = build.pins_before(pins, self.tmp / "checkouts", 1700002500)
        self.assertEqual(pins[0]["state"]["revision"], yams[1])
        self.assertEqual((pins[1]["state"]["revision"], pins[1]["state"]["version"]), (fire[1], "1.1.0"))
        self.assertEqual(pins[2]["state"]["revision"], old[0])
        self.assertEqual([(c["identity"], c["kind"]) for c in changes], [("yams", "branch"), ("alamofire", "version")])
        self.assertEqual(build.parse_time("2023-11-14T22:55:00Z"), 1700002500)
        self.assertEqual(build.pins_before(pins, self.tmp / "checkouts", 1700002500), [])


class FakeGitHub(watch.Fetcher):
    """Stands in for GitHub: releases are local zip files, sources are local folders."""

    def __init__(self):
        self.releases, self.files, self.sources, self.downloads = {}, {}, {}, []

    def publish(self, repo: str, tag: str, asset: Path, source: Path) -> None:
        url = f"https://github.com/{repo}/releases/download/{tag}/{asset.name}"
        self.files[url] = asset
        self.sources[(repo, tag)] = source
        self.releases[repo] = {
            "tag_name": tag,
            "published_at": "2026-12-01T10:00:00Z",
            "assets": [
                {"name": asset.name, "size": asset.stat().st_size, "digest": "sha256:" + attest.sha256_file(asset), "browser_download_url": url},
                {"name": asset.name + ".sha256", "size": 64, "browser_download_url": url + ".sha256"},
            ],
        }

    def latest_release(self, repo: str) -> dict:
        return self.releases[repo]

    def download(self, url: str, dest: Path) -> None:
        self.downloads.append(url)
        shutil.copy2(self.files[url], dest)

    def clone(self, repo: str, tag: str, dest: Path, submodules: bool = False) -> None:
        shutil.copytree(self.sources[(repo, tag)], dest)


@unittest.skipUnless(HAVE_CLANG and shutil.which("codesign"), "needs clang and codesign")
class Service(Tmp):
    def _version(self, tag: str, message: str):
        """A source folder for one version, and the zip its maintainer would publish."""
        src = self.tmp / "sources" / tag
        src.mkdir(parents=True)
        (src / "main.c").write_text(C_SOURCE)
        (src / "build.sh").write_text(BUILD_SH.replace('"recipe"', f'"{message}"'))
        with open(src / "Info.plist", "wb") as f:
            plistlib.dump({"CFBundleExecutable": "Demo", "CFBundleIdentifier": "org.example.demo", "CFBundleVersion": tag, "CFBundleShortVersionString": tag}, f)
        made = self.tmp / "maintainer" / tag
        shutil.copytree(src, made)
        subprocess.run(["/bin/sh", "build.sh"], cwd=str(made), env=dict(os.environ, ZERO_AR_DATE="1"), check=True)
        published = self.tmp / "published" / tag / "Demo.zip"
        published.parent.mkdir(parents=True)
        subprocess.run(["ditto", "-c", "-k", "--keepParent", str(made / "out" / "Demo.app"), str(published)], check=True)
        return src, published

    def _recipe(self) -> Path:
        recipe = self.tmp / "demo-recipe.json"
        recipe.write_text(json.dumps({"commands": ["sh build.sh"], "app": "out/*.app", "env": {"ZERO_AR_DATE": "1"}}))
        return recipe

    def test_attest_writes_an_unsigned_statement(self):
        src, published = self._version("1.0", "one")
        out = self.tmp / "report"
        with contextlib.redirect_stdout(io.StringIO()):
            main(["verify", str(published), str(src), "--recipe", str(self._recipe()), "--workdir", str(self.tmp / "work"), "--out", str(out)])
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            code = main(["attest", str(out / "verify.json"), "--release", str(published), "--source-uri", "git+https://example.org/demo@1.0", "--out", str(out)])
        st = json.loads(printed.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(st, json.loads((out / "attestation.json").read_text()))
        self.assertEqual(st["_type"], "https://in-toto.io/Statement/v1")
        self.assertEqual(st["subject"], [{"name": "Demo.zip", "digest": {"sha256": attest.sha256_file(published)}}])
        self.assertEqual(st["predicateType"], attest.PREDICATE_TYPE)
        pred = st["predicate"]
        self.assertIs(pred["signed"], False)
        self.assertIn(pred["verdict"], (compare.IDENTICAL, compare.EQUIVALENT))
        self.assertEqual(pred["app"]["bundleId"], "org.example.demo")
        self.assertEqual(pred["source"]["uri"], "git+https://example.org/demo@1.0")
        self.assertEqual(pred["rebuild"]["recipe"]["commands"], ["sh build.sh"])
        self.assertEqual(pred["comparison"]["different"], 0)
        self.assertIn("Not signed", (out / "attestation.md").read_text())
        # Another file than the one the report was made from is refused.
        other = self.tmp / "other.zip"
        other.write_bytes(b"not the release")
        with self.assertRaises(SystemExit):
            main(["attest", str(out / "verify.json"), "--release", str(other)])

    def test_watch_looks_then_fetches(self):
        gh = FakeGitHub()
        src1, zip1 = self._version("1.0", "one")
        gh.publish("example/demo", "1.0", zip1, src1)
        gh.releases["example/other"] = {"tag_name": "9", "published_at": "2026-12-01T10:00:00Z", "assets": []}
        wl = self.tmp / "watchlist.json"
        wl.write_text(json.dumps({"apps": [
            {"name": "demo", "repo": "example/demo", "asset": "Demo*.zip", "recipe": self._recipe().name},
            {"name": "other", "repo": "example/other", "asset": "Other.dmg"},
        ]}))
        state = self.tmp / "state"

        def run(fetch: bool) -> dict:
            return watch.watch(str(wl), state=str(state), fetch=fetch, fetcher=gh, run=main, workdir=str(self.tmp / "work"))

        # Looking only: nothing is downloaded, the release is reported as new.
        first = run(False)
        demo, other = first["apps"]
        self.assertEqual((demo["status"], demo["latest"]["tag"], demo["latest"]["asset"]), ("new", "1.0", "Demo.zip"))
        self.assertEqual(other["status"], "error")
        self.assertEqual(gh.downloads, [])
        self.assertFalse((state / "demo").exists())
        self.assertIn("new, not fetched", (state / "index.md").read_text())

        # Fetching: download, rebuild, attest. No earlier release to compare with.
        demo = run(True)["apps"][0]
        self.assertEqual(demo["status"], "processed")
        done = demo["processed"]
        self.assertIn(done["verdict"], (compare.IDENTICAL, compare.EQUIVALENT))
        self.assertEqual(done["sha256"], attest.sha256_file(zip1))
        self.assertIsNone(done["changes_notable"])
        self.assertFalse((state / "demo" / "1.0" / "src").exists())
        st = json.loads((state / "demo" / "1.0" / "attestation.json").read_text())
        self.assertEqual(st["subject"][0]["digest"]["sha256"], done["sha256"])
        self.assertEqual(len(gh.downloads), 1)
        run(True)  # the same release again: nothing to do
        self.assertEqual(len(gh.downloads), 1)

        # A new release that names a new host.
        src2, zip2 = self._version("2.0", "https://telemetry.example.net/x")
        gh.publish("example/demo", "2.0", zip2, src2)
        demo = run(False)["apps"][0]
        self.assertEqual((demo["status"], demo["processed"]["tag"]), ("new", "1.0"))
        self.assertIn("last processed: 1.0", (state / "index.md").read_text())
        demo = run(True)["apps"][0]
        done = demo["processed"]
        self.assertEqual((done["tag"], done["previous_tag"]), ("2.0", "1.0"))
        self.assertGreaterEqual(done["changes_notable"], 1)
        self.assertIn("telemetry.example.net", (state / "demo" / "2.0" / "changes" / "changes.md").read_text())
        self.assertIn(done["verdict"], (compare.IDENTICAL, compare.EQUIVALENT))
        self.assertEqual([h["tag"] for h in demo["history"]], ["1.0", "2.0"])
        index = json.loads((state / "index.json").read_text())
        self.assertEqual(index["apps"][0]["processed"]["tag"], "2.0")
        self.assertIn("| demo | example/demo | 2.0 |", (state / "index.md").read_text())

    def test_watch_refuses_names_that_are_not_names(self):
        release = {"tag_name": "--upload-pack=x", "assets": [{"name": "Demo.zip", "browser_download_url": "https://github.com/x/y/z"}]}
        with self.assertRaises(RuntimeError):
            watch.pick_asset(release, "Demo.zip")
        with self.assertRaises(RuntimeError):
            watch.Fetcher().download("https://example.org/Demo.zip", self.tmp / "x")
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({"apps": [{"name": "x", "repo": "not a repo", "asset": "a"}]}))
        with self.assertRaises(SystemExit):
            watch.load_watchlist(str(bad))


if __name__ == "__main__":
    unittest.main()

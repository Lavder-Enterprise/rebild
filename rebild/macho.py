"""A small Mach-O reader: universal headers, load commands, segments and sections.

Only what rebild needs to explain differences between two builds. Pure Python,
no dependencies.
"""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

FAT_MAGIC = 0xCAFEBABE
FAT_MAGIC_64 = 0xCAFEBABF
MH_MAGIC = 0xFEEDFACE
MH_MAGIC_64 = 0xFEEDFACF

LC_REQ_DYLD = 0x80000000

LOAD_COMMANDS = {
    0x1: "LC_SEGMENT",
    0x2: "LC_SYMTAB",
    0xB: "LC_DYSYMTAB",
    0xC: "LC_LOAD_DYLIB",
    0xD: "LC_ID_DYLIB",
    0xE: "LC_LOAD_DYLINKER",
    0xF: "LC_ID_DYLINKER",
    0x18 | LC_REQ_DYLD: "LC_LOAD_WEAK_DYLIB",
    0x19: "LC_SEGMENT_64",
    0x1B: "LC_UUID",
    0x1C | LC_REQ_DYLD: "LC_RPATH",
    0x1D: "LC_CODE_SIGNATURE",
    0x1E: "LC_SEGMENT_SPLIT_INFO",
    0x1F | LC_REQ_DYLD: "LC_REEXPORT_DYLIB",
    0x21: "LC_ENCRYPTION_INFO",
    0x22: "LC_DYLD_INFO",
    0x22 | LC_REQ_DYLD: "LC_DYLD_INFO_ONLY",
    0x23 | LC_REQ_DYLD: "LC_LOAD_UPWARD_DYLIB",
    0x24: "LC_VERSION_MIN_MACOSX",
    0x26: "LC_FUNCTION_STARTS",
    0x27: "LC_DYLD_ENVIRONMENT",
    0x28 | LC_REQ_DYLD: "LC_MAIN",
    0x29: "LC_DATA_IN_CODE",
    0x2A: "LC_SOURCE_VERSION",
    0x2B: "LC_DYLIB_CODE_SIGN_DRS",
    0x2C: "LC_ENCRYPTION_INFO_64",
    0x2D: "LC_LINKER_OPTION",
    0x2E: "LC_LINKER_OPTIMIZATION_HINT",
    0x31: "LC_NOTE",
    0x32: "LC_BUILD_VERSION",
    0x33 | LC_REQ_DYLD: "LC_DYLD_EXPORTS_TRIE",
    0x34 | LC_REQ_DYLD: "LC_DYLD_CHAINED_FIXUPS",
    0x35 | LC_REQ_DYLD: "LC_FILESET_ENTRY",
    0x36: "LC_ATOM_INFO",
}

# Load commands of the form linkedit_data_command {cmd, cmdsize, dataoff, datasize}.
LINKEDIT_DATA_COMMANDS = {
    "LC_CODE_SIGNATURE",
    "LC_SEGMENT_SPLIT_INFO",
    "LC_FUNCTION_STARTS",
    "LC_DATA_IN_CODE",
    "LC_DYLIB_CODE_SIGN_DRS",
    "LC_LINKER_OPTIMIZATION_HINT",
    "LC_DYLD_EXPORTS_TRIE",
    "LC_DYLD_CHAINED_FIXUPS",
    "LC_ATOM_INFO",
}

CPU_TYPES = {
    7: "i386",
    0x01000007: "x86_64",
    12: "arm",
    0x0100000C: "arm64",
    0x0200000C: "arm64_32",
}

PLATFORMS = {1: "macOS", 2: "iOS", 3: "tvOS", 4: "watchOS", 6: "macCatalyst", 11: "visionOS"}
BUILD_TOOLS = {1: "clang", 2: "swift", 3: "ld", 4: "lld"}

# Section types whose contents are not stored in the file.
ZEROFILL_TYPES = {0x1, 0xC, 0x12}

# Absolute paths that betray the machine a binary was built on.
PATH_PREFIXES = (
    b"/Users/",
    b"/private/",
    b"/tmp/",
    b"/var/folders/",
    b"/Volumes/",
    b"/home/",
    b"/opt/",
    b"/Applications/Xcode",
    b"/Library/Developer/",
)
_PATH_RE = re.compile(
    rb"(?:" + rb"|".join(re.escape(p) for p in PATH_PREFIXES) + rb")[\x21-\x7e][\x20-\x7e]{1,1022}"
)


_BUILD_PATH_RE = re.compile(
    r"\.(swift|m|mm|c|cc|cpp|cxx|h|hh|hpp|metal|xib|storyboard|xcassets|o|a|swiftmodule|modulemap)\b"
    r"|/DerivedData/|/SourcePackages/|/Intermediates\.noindex/|/Build/Products/|/\.build/"
)


def is_build_path(p: str) -> bool:
    """True for a path that names a source or build file, not a constant like /tmp/."""
    return bool(_BUILD_PATH_RE.search(p))


class MachOError(Exception):
    pass


def _cstr(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("utf-8", "replace")


def version_string(v: int) -> str:
    """Decode an X.Y.Z version packed as xxxx.yy.zz."""
    major, minor, patch = v >> 16, (v >> 8) & 0xFF, v & 0xFF
    return f"{major}.{minor}" + (f".{patch}" if patch else "")


@dataclass
class Section:
    segname: str
    sectname: str
    addr: int
    size: int
    offset: int
    flags: int

    @property
    def name(self) -> str:
        return f"{self.segname},{self.sectname}"

    @property
    def zerofill(self) -> bool:
        return (self.flags & 0xFF) in ZEROFILL_TYPES


@dataclass
class Segment:
    name: str
    vmaddr: int
    vmsize: int
    fileoff: int
    filesize: int
    sections: List[Section] = field(default_factory=list)


@dataclass
class LoadCommand:
    cmd: int
    cmdsize: int
    offset: int  # from the start of the slice
    raw: bytes

    @property
    def name(self) -> str:
        return LOAD_COMMANDS.get(self.cmd, f"LC_0x{self.cmd:x}")


@dataclass
class Slice:
    """One architecture of a Mach-O file."""

    arch: str
    file_offset: int
    data: bytes
    filetype: int = 0
    flags: int = 0
    is64: bool = True
    load_commands: List[LoadCommand] = field(default_factory=list)
    segments: List[Segment] = field(default_factory=list)
    header_size: int = 0
    sizeofcmds: int = 0

    @property
    def sections(self) -> List[Section]:
        return [s for seg in self.segments for s in seg.sections]

    def command(self, name: str) -> Optional[LoadCommand]:
        for lc in self.load_commands:
            if lc.name == name:
                return lc
        return None

    @property
    def uuid(self) -> Optional[str]:
        lc = self.command("LC_UUID")
        if lc is None:
            return None
        u = lc.raw[8:24].hex().upper()
        return f"{u[0:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:32]}"

    @property
    def build_version(self) -> Optional[dict]:
        lc = self.command("LC_BUILD_VERSION")
        if lc is None:
            return None
        platform, minos, sdk, ntools = struct.unpack_from("<4I", lc.raw, 8)
        tools = []
        for i in range(ntools):
            tool, ver = struct.unpack_from("<2I", lc.raw, 24 + 8 * i)
            tools.append({"tool": BUILD_TOOLS.get(tool, str(tool)), "version": version_string(ver)})
        return {
            "platform": PLATFORMS.get(platform, str(platform)),
            "minos": version_string(minos),
            "sdk": version_string(sdk),
            "tools": tools,
        }

    @property
    def code_signature(self) -> Optional[Tuple[int, int]]:
        lc = self.command("LC_CODE_SIGNATURE")
        if lc is None:
            return None
        return struct.unpack_from("<2I", lc.raw, 8)

    def dylibs(self) -> List[str]:
        out = []
        for lc in self.load_commands:
            if lc.name in ("LC_LOAD_DYLIB", "LC_LOAD_WEAK_DYLIB", "LC_REEXPORT_DYLIB", "LC_LOAD_UPWARD_DYLIB"):
                (off,) = struct.unpack_from("<I", lc.raw, 8)
                out.append(_cstr(lc.raw[off:]))
        return out

    def rpaths(self) -> List[str]:
        out = []
        for lc in self.load_commands:
            if lc.name == "LC_RPATH":
                (off,) = struct.unpack_from("<I", lc.raw, 8)
                out.append(_cstr(lc.raw[off:]))
        return out

    def linkedit_regions(self) -> Dict[str, Tuple[int, int]]:
        """Named (offset, size) ranges inside __LINKEDIT, from the load commands."""
        regions: Dict[str, Tuple[int, int]] = {}
        for lc in self.load_commands:
            name = lc.name
            if name in LINKEDIT_DATA_COMMANDS:
                off, size = struct.unpack_from("<2I", lc.raw, 8)
                if size:
                    regions[name.replace("LC_", "").lower()] = (off, size)
            elif name == "LC_SYMTAB":
                symoff, nsyms, stroff, strsize = struct.unpack_from("<4I", lc.raw, 8)
                if nsyms:
                    regions["symbol_table"] = (symoff, nsyms * (16 if self.is64 else 12))
                if strsize:
                    regions["string_table"] = (stroff, strsize)
            elif name == "LC_DYSYMTAB":
                v = struct.unpack_from("<18I", lc.raw, 8)
                indirectsymoff, nindirectsyms = v[12], v[13]
                extreloff, nextrel, locreloff, nlocrel = v[14], v[15], v[16], v[17]
                if nindirectsyms:
                    regions["indirect_symbols"] = (indirectsymoff, nindirectsyms * 4)
                if nextrel:
                    regions["external_relocations"] = (extreloff, nextrel * 8)
                if nlocrel:
                    regions["local_relocations"] = (locreloff, nlocrel * 8)
            elif name in ("LC_DYLD_INFO", "LC_DYLD_INFO_ONLY"):
                v = struct.unpack_from("<10I", lc.raw, 8)
                for label, (off, size) in zip(
                    ("rebase_info", "bind_info", "weak_bind_info", "lazy_bind_info", "export_info"),
                    zip(v[0::2], v[1::2]),
                ):
                    if size:
                        regions[label] = (off, size)
        return regions

    def regions(self) -> List[Tuple[str, int, int, str]]:
        """Every named byte range of the slice: (name, offset, size, kind).

        kind is "header", "load_command", "section" or "linkedit".
        """
        out: List[Tuple[str, int, int, str]] = [("mach_header", 0, self.header_size, "header")]
        for i, lc in enumerate(self.load_commands):
            out.append((f"{lc.name}#{i}", lc.offset, lc.cmdsize, "load_command"))
        for s in self.sections:
            if not s.zerofill and s.size and s.offset:
                out.append((s.name, s.offset, s.size, "section"))
        for name, (off, size) in self.linkedit_regions().items():
            out.append((f"__LINKEDIT:{name}", off, size, "linkedit"))
        return out

    def leaked_paths(self) -> List[str]:
        """Absolute paths of the build machine: source files, DerivedData, package checkouts."""
        found = {m.group(0).decode("ascii", "replace") for m in _PATH_RE.finditer(self.data)}
        return sorted(p for p in found if is_build_path(p))

    def build_path_spans(self) -> List[Tuple[int, int]]:
        """(start, end) byte ranges of the build paths found in the slice."""
        return [
            (m.start(), m.end())
            for m in _PATH_RE.finditer(self.data)
            if is_build_path(m.group(0).decode("ascii", "replace"))
        ]

    def absolute_strings(self) -> List[str]:
        """Every string that looks like an absolute path, including constants such as /tmp/."""
        return sorted({m.group(0).decode("ascii", "replace") for m in _PATH_RE.finditer(self.data)})


# Code signature blobs (big-endian), from Apple's Security framework (cs_blobs.h).
CSMAGIC_EMBEDDED_SIGNATURE = 0xFADE0CC0
CSMAGIC_CODEDIRECTORY = 0xFADE0C02
CSSLOT_CODEDIRECTORY = 0
CSSLOT_ALTERNATE_CODEDIRECTORIES = 0x1000
HASH_TYPES = {1: ("sha1", 20), 2: ("sha256", 32), 3: ("sha256", 20), 4: ("sha384", 48)}


def code_directory(sl: "Slice") -> Optional[dict]:
    """The best CodeDirectory of a signed slice: hash type, page size, code limit and page hashes."""
    cs = sl.code_signature
    if cs is None:
        return None
    off, size = cs
    blob = sl.data[off : off + size]
    if len(blob) < 12:
        return None
    magic, _length, count = struct.unpack_from(">III", blob, 0)
    if magic != CSMAGIC_EMBEDDED_SIGNATURE:
        return None
    best = None
    for i in range(count):
        typ, boff = struct.unpack_from(">II", blob, 12 + 8 * i)
        if typ != CSSLOT_CODEDIRECTORY and not (CSSLOT_ALTERNATE_CODEDIRECTORIES <= typ < CSSLOT_ALTERNATE_CODEDIRECTORIES + 5):
            continue
        if boff + 44 > len(blob):
            continue
        (cmagic, clen, version, flags, hash_off, _ident, _nspecial, ncode, limit) = struct.unpack_from(">9I", blob, boff)
        if cmagic != CSMAGIC_CODEDIRECTORY:
            continue
        hash_size, hash_type, _platform, page_log2 = struct.unpack_from(">BBBB", blob, boff + 36)
        if version >= 0x20300 and boff + 64 <= len(blob):
            (limit64,) = struct.unpack_from(">Q", blob, boff + 56)
            if limit64:
                limit = limit64
        if hash_type not in HASH_TYPES:
            continue
        cd = {
            "hash": HASH_TYPES[hash_type][0],
            "hash_size": hash_size,
            "page_size": (1 << page_log2) if page_log2 else 0,
            "code_limit": limit,
            "flags": flags,
            "hashes": [blob[boff + hash_off + k * hash_size : boff + hash_off + (k + 1) * hash_size] for k in range(ncode)],
        }
        if best is None or HASH_TYPES[hash_type][1] > HASH_TYPES[best["_type"]][1]:
            cd["_type"] = hash_type
            best = cd
    if best:
        best.pop("_type", None)
    return best


def signed_page_matches(cd: dict, data: bytes, header_end: int) -> dict:
    """Hash the pages of an unsigned slice the way the CodeDirectory did, and count matches.

    The pages up to header_end hold the Mach-O header and load commands, which signing
    changes (LC_CODE_SIGNATURE, __LINKEDIT sizes), so they are counted apart. This is
    how Secluso's verifier anchors its comparison in the release signature.
    """
    import hashlib

    ps, limit = cd["page_size"], cd["code_limit"]
    hashes = cd["hashes"]
    if limit - 16 < len(data) < limit:
        # codesign pads the end of __LINKEDIT to 16 bytes before the signature, and
        # --remove-signature drops that padding again: put it back.
        data = data + b"\0" * (limit - len(data))
    match = []
    for k, want in enumerate(hashes):
        start = k * ps
        page = data[start : min(start + ps, limit)]
        got = hashlib.new(cd["hash"], page).digest()[: cd["hash_size"]]
        match.append(got == want)
    nhead = min(len(match), (header_end + ps - 1) // ps) if ps else 0
    head, rest = match[:nhead], match[nhead:]
    return {
        "hash": cd["hash"],
        "page_size": ps,
        "pages": len(hashes),
        "header_pages": nhead,
        "header_pages_matching": sum(head),
        "other_pages": len(rest),
        "other_pages_matching": sum(rest),
        "first_mismatch": next((nhead + k for k, m in enumerate(rest) if not m), None),
    }


def is_macho(head: bytes) -> bool:
    if len(head) < 8:
        return False
    (magic_be,) = struct.unpack(">I", head[:4])
    (magic_le,) = struct.unpack("<I", head[:4])
    if magic_le in (MH_MAGIC, MH_MAGIC_64):
        return True
    if magic_be in (FAT_MAGIC, FAT_MAGIC_64):
        # Java class files share 0xCAFEBABE; their "nfat_arch" is a class version >= 45.
        (nfat,) = struct.unpack(">I", head[4:8])
        return 0 < nfat < 45
    return False


def is_macho_file(path) -> bool:
    try:
        with open(path, "rb") as f:
            return is_macho(f.read(8))
    except OSError:
        return False


def _parse_thin(data: bytes, file_offset: int, arch_hint: Optional[str] = None) -> Slice:
    (magic,) = struct.unpack_from("<I", data, 0)
    if magic == MH_MAGIC_64:
        cputype, cpusubtype, filetype, ncmds, sizeofcmds, flags, _ = struct.unpack_from("<iiIIIII", data, 4)
        is64, header_size = True, 32
    elif magic == MH_MAGIC:
        cputype, cpusubtype, filetype, ncmds, sizeofcmds, flags = struct.unpack_from("<iiIIII", data, 4)
        is64, header_size = False, 28
    else:
        raise MachOError(f"not a thin Mach-O (magic 0x{magic:08x})")
    arch = CPU_TYPES.get(cputype & 0xFFFFFFFF, f"cpu{cputype}")
    if arch == "arm64" and (cpusubtype & 0xFF) == 2:
        arch = "arm64e"
    sl = Slice(
        arch=arch_hint or arch,
        file_offset=file_offset,
        data=data,
        filetype=filetype,
        flags=flags,
        is64=is64,
        header_size=header_size,
        sizeofcmds=sizeofcmds,
    )
    off = header_size
    end = header_size + sizeofcmds
    for _ in range(ncmds):
        if off + 8 > len(data) or off + 8 > end:
            raise MachOError("truncated load commands")
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmdsize < 8 or off + cmdsize > len(data):
            raise MachOError("bad load command size")
        lc = LoadCommand(cmd=cmd, cmdsize=cmdsize, offset=off, raw=data[off : off + cmdsize])
        sl.load_commands.append(lc)
        if lc.name == "LC_SEGMENT_64":
            segname = _cstr(lc.raw[8:24])
            vmaddr, vmsize, fileoff, filesize, _maxprot, _initprot, nsects, _flags = struct.unpack_from(
                "<QQQQiiII", lc.raw, 24
            )
            seg = Segment(segname, vmaddr, vmsize, fileoff, filesize)
            for i in range(nsects):
                base = 72 + 80 * i
                sectname = _cstr(lc.raw[base : base + 16])
                sseg = _cstr(lc.raw[base + 16 : base + 32])
                addr, size, offset, _align, _reloff, _nreloc, sflags = struct.unpack_from(
                    "<QQIIIII", lc.raw, base + 32
                )
                seg.sections.append(Section(sseg, sectname, addr, size, offset, sflags))
            sl.segments.append(seg)
        elif lc.name == "LC_SEGMENT":
            segname = _cstr(lc.raw[8:24])
            vmaddr, vmsize, fileoff, filesize, _maxprot, _initprot, nsects, _flags = struct.unpack_from(
                "<IIIIiiII", lc.raw, 24
            )
            seg = Segment(segname, vmaddr, vmsize, fileoff, filesize)
            for i in range(nsects):
                base = 56 + 68 * i
                sectname = _cstr(lc.raw[base : base + 16])
                sseg = _cstr(lc.raw[base + 16 : base + 32])
                addr, size, offset, _align, _reloff, _nreloc, sflags = struct.unpack_from(
                    "<IIIIIII", lc.raw, base + 32
                )
                seg.sections.append(Section(sseg, sectname, addr, size, offset, sflags))
            sl.segments.append(seg)
        off += cmdsize
    return sl


def parse(data: bytes) -> List[Slice]:
    """Parse a thin or universal Mach-O into its slices."""
    if len(data) < 8:
        raise MachOError("file too small")
    (magic_be,) = struct.unpack_from(">I", data, 0)
    if magic_be in (FAT_MAGIC, FAT_MAGIC_64):
        (nfat,) = struct.unpack_from(">I", data, 4)
        slices = []
        for i in range(nfat):
            if magic_be == FAT_MAGIC:
                cputype, cpusubtype, offset, size, _align = struct.unpack_from(">iiIII", data, 8 + 20 * i)
            else:
                cputype, cpusubtype, offset, size, _align, _res = struct.unpack_from(">iiQQII", data, 8 + 32 * i)
            arch = CPU_TYPES.get(cputype & 0xFFFFFFFF, f"cpu{cputype}")
            if arch == "arm64" and (cpusubtype & 0xFF) == 2:
                arch = "arm64e"
            slices.append(_parse_thin(data[offset : offset + size], offset, arch))
        return slices
    return [_parse_thin(data, 0)]


def parse_file(path) -> List[Slice]:
    with open(path, "rb") as f:
        return parse(f.read())


def count_differing_bytes(a: bytes, b: bytes, chunk: int = 4096) -> int:
    """Number of differing byte positions over the common length, plus the length difference."""
    n = min(len(a), len(b))
    diff = abs(len(a) - len(b))
    for start in range(0, n, chunk):
        ca, cb = a[start : start + chunk], b[start : start + chunk]
        if ca != cb:
            diff += sum(1 for x, y in zip(ca, cb) if x != y)
    return diff


# Load commands whose differences are bookkeeping about the build, not code.
METADATA_COMMANDS = {"LC_UUID", "LC_BUILD_VERSION", "LC_SOURCE_VERSION", "LC_VERSION_MIN_MACOSX"}


BYTE_CAUSES = ("uuid", "build-version", "build-path", "other")


def differing_bytes_by_cause(a: Slice, b: Slice) -> Optional[dict]:
    """How many bytes of two slices differ, and what they are.

    "uuid" is the payload of LC_UUID; "build-version" the other load commands that only
    record the build (LC_BUILD_VERSION, LC_VERSION_MIN_MACOSX, LC_SOURCE_VERSION);
    "build-path" bytes inside embedded build path strings; "other" everything else: code,
    data, symbol tables, any other load command. None when the slices have different
    sizes: then positions do not correspond and a count would mean nothing.
    """
    if len(a.data) != len(b.data):
        return None
    out = {"total": count_differing_bytes(a.data, b.data), "uuid": 0, "build-version": 0, "build-path": 0}
    if [lc.name for lc in a.load_commands] == [lc.name for lc in b.load_commands]:
        for la, lb in zip(a.load_commands, b.load_commands):
            if la.raw != lb.raw and len(la.raw) == len(lb.raw) and la.name in METADATA_COMMANDS:
                out["uuid" if la.name == "LC_UUID" else "build-version"] += count_differing_bytes(la.raw, lb.raw)
    end = 0
    for s, e in sorted(a.build_path_spans() + b.build_path_spans()):
        s = max(s, end)  # spans can overlap
        if s < e:
            if a.data[s:e] != b.data[s:e]:
                out["build-path"] += count_differing_bytes(a.data[s:e], b.data[s:e])
            end = e
    out["other"] = out["total"] - out["uuid"] - out["build-version"] - out["build-path"]
    return out


def diff_slices(a: Slice, b: Slice, limit: int = 40) -> dict:
    """Explain how two slices of the same architecture differ."""
    result: dict = {
        "arch": a.arch,
        "identical": a.data == b.data,
        "size": [len(a.data), len(b.data)],
        "uuid": [a.uuid, b.uuid],
    }
    if result["identical"]:
        return result

    bva, bvb = a.build_version, b.build_version
    if bva != bvb:
        result["build_version"] = [bva, bvb]
    result["bytes"] = differing_bytes_by_cause(a, b)

    # Load commands: pair them by position when the shapes match.
    lc_changes = []
    names_a = [lc.name for lc in a.load_commands]
    names_b = [lc.name for lc in b.load_commands]
    if names_a != names_b:
        lc_changes.append(
            {
                "kind": "structure",
                "only_a": sorted(set(names_a) - set(names_b)),
                "only_b": sorted(set(names_b) - set(names_a)),
                "count": [len(names_a), len(names_b)],
            }
        )
    else:
        for la, lb in zip(a.load_commands, b.load_commands):
            if la.raw != lb.raw:
                entry: dict = {"command": la.name}
                if la.name == "LC_SEGMENT_64" or la.name == "LC_SEGMENT":
                    entry["segment"] = _cstr(la.raw[8:24])
                lc_changes.append(entry)
    result["load_commands"] = lc_changes

    spans = sorted(a.build_path_spans() + b.build_path_spans())
    # Sections and __LINKEDIT pieces, matched by name.
    ra = {name: (off, size, kind) for name, off, size, kind in a.regions() if kind in ("section", "linkedit")}
    rb = {name: (off, size, kind) for name, off, size, kind in b.regions() if kind in ("section", "linkedit")}
    changed = []
    for name in sorted(set(ra) | set(rb)):
        if name not in ra or name not in rb:
            changed.append({"name": name, "only": "a" if name in ra else "b"})
            continue
        (oa, sa, kind), (ob, sb, _) = ra[name], rb[name]
        da, db = a.data[oa : oa + sa], b.data[ob : ob + sb]
        if da != db:
            entry = {
                "name": name,
                "kind": kind,
                "size": [sa, sb],
                "moved": oa != ob,
                "differing_bytes": count_differing_bytes(da, db),
            }
            if kind == "section" and sa == sb and oa == ob:
                entry["paths_only"] = _only_in_spans(da, db, oa, spans)
            changed.append(entry)
    result["regions_changed"] = len(changed)
    result["regions"] = changed[:limit]

    pairs = edx_immediate_pairs(a, b)
    if pairs is not None:
        deltas = [x - y for x, y in pairs]
        result["edx_immediates"] = {
            "count": len(deltas),
            "deltas": sorted(set(deltas)),
            "by_delta": {str(d): deltas.count(d) for d in sorted(set(deltas))},
            "pairs": [list(p) for p in pairs[:400]],
        }

    pa, pb = a.leaked_paths(), b.leaked_paths()
    result["paths"] = [len(pa), len(pb)]
    result["paths_differ"] = pa != pb

    content_changed = [c for c in changed if c.get("kind") == "section" or c.get("only")]
    linkedit_changed = [c for c in changed if c.get("kind") == "linkedit"]
    meta_only = (
        not content_changed
        and not linkedit_changed
        and names_a == names_b
        and all(c.get("command") in METADATA_COMMANDS for c in lc_changes)
        and len(a.data) == len(b.data)
        and _outside_regions_equal(a, b)
    )
    result["metadata_only"] = meta_only
    # Same layout, and every changed byte sits inside an embedded build path string.
    result["paths_only"] = (
        not meta_only
        and bool(content_changed)
        and not linkedit_changed
        and names_a == names_b
        and all(c.get("command") in METADATA_COMMANDS for c in lc_changes)
        and len(a.data) == len(b.data)
        and all(c.get("paths_only") for c in content_changed)
        and _outside_regions_equal(a, b)
    )
    return result


def edx_immediate_deltas(a: Slice, b: Slice) -> Optional[List[int]]:
    """imm_a - imm_b for each pair of edx_immediate_pairs, or None."""
    pairs = edx_immediate_pairs(a, b)
    return None if pairs is None else [x - y for x, y in pairs]


def edx_immediate_pairs(a: Slice, b: Slice) -> Optional[List[Tuple[int, int]]]:
    """x86_64 only: when every differing byte of __TEXT,__text lies in the operand of a
    `mov edx, imm32` (BA xx xx xx xx) present on both sides, return (imm_a, imm_b) for each
    such instruction; otherwise None.

    Swift release code passes the length of the source file path to
    swift_isEscapingClosureAtFileLocation in edx, so a build path that is N characters
    longer shows up as these immediates differing by N.
    """
    if a.arch != "x86_64" or b.arch != "x86_64":
        return None
    ta = [s for s in a.sections if s.name == "__TEXT,__text"]
    tb = [s for s in b.sections if s.name == "__TEXT,__text"]
    if not ta or not tb or (ta[0].offset, ta[0].size) != (tb[0].offset, tb[0].size):
        return None
    off, size = ta[0].offset, ta[0].size
    da, db = a.data[off : off + size], b.data[off : off + size]
    if da == db:
        return None
    starts = set()
    chunk = 4096
    for base in range(0, size, chunk):
        ca, cb = da[base : base + chunk], db[base : base + chunk]
        if ca == cb:
            continue
        for i, (x, y) in enumerate(zip(ca, cb)):
            if x == y:
                continue
            pos = base + i
            found = None
            for st in range(pos - 1, pos - 5, -1):
                if st >= 0 and da[st] == 0xBA and db[st] == 0xBA and st + 4 >= pos:
                    found = st
                    break
            if found is None:
                return None
            starts.add(found)
    pairs = []
    for st in sorted(starts):
        (ia,) = struct.unpack_from("<I", da, st + 1)
        (ib,) = struct.unpack_from("<I", db, st + 1)
        pairs.append((ia, ib))
    return pairs


STUB_SECTIONS = {"__TEXT,__stubs", "__TEXT,__objc_stubs", "__TEXT,__auth_stubs"}


def _arm64_got_loads(sl: Slice, sect: Section) -> Dict[int, int]:
    """Map the offset of each ADRP+LDR pair in an arm64 stub section to the address it loads."""
    out: Dict[int, int] = {}
    data = sl.data[sect.offset : sect.offset + sect.size]
    for i in range(0, len(data) - 7, 4):
        (w1, w2) = struct.unpack_from("<II", data, i)
        if (w1 & 0x9F000000) != 0x90000000:  # ADRP
            continue
        rd = w1 & 0x1F
        if (w2 & 0xFFC00000) != 0xF9400000 or ((w2 >> 5) & 0x1F) != rd:  # LDR Xt, [Xn, #imm]
            continue
        immlo = (w1 >> 29) & 0x3
        immhi = (w1 >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        if imm & (1 << 20):
            imm -= 1 << 21
        pc = sect.addr + i
        page = (pc & ~0xFFF) + (imm << 12)
        out[i] = page + ((w2 >> 10) & 0xFFF) * 8
    return out


def got_slot_only(a: Slice, b: Slice, binds_a: Dict[int, str], binds_b: Dict[int, str], regions: List[dict]) -> bool:
    """True when every changed stub instruction loads a GOT slot bound to the same symbol
    on both sides: the linker picked another of two equivalent slots."""
    if a.arch not in ("arm64", "arm64e") or not regions:
        return False
    secs_a = {x.name: x for x in a.sections}
    secs_b = {x.name: x for x in b.sections}
    for r in regions:
        name = r["name"]
        if name not in STUB_SECTIONS or r.get("moved") or r["size"][0] != r["size"][1]:
            return False
        sa, sb = secs_a[name], secs_b[name]
        la, lb = _arm64_got_loads(a, sa), _arm64_got_loads(b, sb)
        da = a.data[sa.offset : sa.offset + sa.size]
        db = b.data[sb.offset : sb.offset + sb.size]
        covered = set()
        for i in set(la) | set(lb):
            ta, tb = la.get(i), lb.get(i)
            if ta is None or tb is None:
                continue
            if da[i : i + 8] != db[i : i + 8]:
                if binds_a.get(ta) is None or binds_a.get(ta) != binds_b.get(tb):
                    return False
            covered.update(range(i, i + 8))
        for j in range(0, len(da), 4):
            if da[j : j + 4] != db[j : j + 4] and j not in covered:
                return False
    return True


def got_binds(path, arch: str) -> Dict[int, str]:
    """GOT address -> bound symbol, from `dyld_info -fixups`."""
    import subprocess

    r = subprocess.run(
        ["xcrun", "dyld_info", "-arch", arch, "-fixups", str(path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    out: Dict[int, str] = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[3] == "bind" and parts[2].startswith("0x"):
            out[int(parts[2], 16)] = parts[4]
    return out


def _only_in_spans(da: bytes, db: bytes, base: int, spans: List[Tuple[int, int]]) -> bool:
    """True when every differing byte of two equal-size regions lies inside one of spans."""
    if not spans:
        return False
    import bisect

    starts = [s for s, _e in spans]
    chunk = 4096
    for start in range(0, len(da), chunk):
        ca, cb = da[start : start + chunk], db[start : start + chunk]
        if ca == cb:
            continue
        for i, (x, y) in enumerate(zip(ca, cb)):
            if x == y:
                continue
            pos = base + start + i
            k = bisect.bisect_right(starts, pos) - 1
            if k < 0 or not (spans[k][0] <= pos < spans[k][1]):
                # spans may overlap; look back a little
                if not any(s <= pos < e for s, e in spans[max(0, k - 4) : k + 1]):
                    return False
    return True


def normalize_universal(path, align: int = 14) -> bool:
    """Rewrite a universal file with every slice at a 16 KiB boundary, in place.

    codesign raises the x86_64 alignment to 2^14 and moves slices when it signs, and
    --remove-signature keeps that layout, so an unsigned and a signed-then-unsigned
    copy of the same slices differ only in the universal header. After this rewrite
    two files are equal exactly when their slices (and their order) are equal.
    Returns True when the file was rewritten.
    """
    with open(path, "rb") as f:
        data = f.read()
    (magic,) = struct.unpack_from(">I", data, 0)
    if magic not in (FAT_MAGIC, FAT_MAGIC_64):
        return False
    (nfat,) = struct.unpack_from(">I", data, 4)
    entries = []
    for i in range(nfat):
        if magic == FAT_MAGIC:
            cputype, cpusubtype, offset, size, _a = struct.unpack_from(">iiIII", data, 8 + 20 * i)
        else:
            cputype, cpusubtype, offset, size, _a, _r = struct.unpack_from(">iiQQII", data, 8 + 32 * i)
        entries.append((cputype, cpusubtype, data[offset : offset + size]))
    step = 1 << align
    out = bytearray(struct.pack(">II", FAT_MAGIC, nfat))
    offset = step
    layout = []
    for cputype, cpusubtype, body in entries:
        layout.append((cputype, cpusubtype, offset, len(body)))
        offset = (offset + len(body) + step - 1) // step * step
    for cputype, cpusubtype, off, size in layout:
        out += struct.pack(">iiIII", cputype, cpusubtype, off, size, align)
    for (_c, _s, off, size), (_c2, _s2, body) in zip(layout, entries):
        out += b"\0" * (off - len(out))
        out += body
    out = bytes(out)
    if out == data:
        return False
    with open(path, "wb") as f:
        f.write(out)
    return True


def normalize_linkedit_vmsize(path, page: int = 0x4000) -> int:
    """Set __LINKEDIT vmsize to its file size rounded up to 16 KiB, in place.

    After `codesign --remove-signature` the vmsize still reflects the removed
    signature, which differs between a Developer ID and an ad-hoc signature. The
    value carries no other information. Returns the number of slices patched.
    """
    with open(path, "rb") as f:
        data = f.read()
    patched = 0
    out = bytearray(data)
    for sl in parse(data):
        for lc in sl.load_commands:
            if lc.name != "LC_SEGMENT_64" or _cstr(lc.raw[8:24]) != "__LINKEDIT":
                continue
            (vmsize, _fileoff, filesize) = struct.unpack_from("<QQQ", lc.raw, 32)
            want = (filesize + page - 1) // page * page
            if vmsize != want:
                struct.pack_into("<Q", out, sl.file_offset + lc.offset + 32, want)
                patched += 1
    if patched:
        with open(path, "wb") as f:
            f.write(bytes(out))
    return patched


def _outside_regions_equal(a: Slice, b: Slice) -> bool:
    """True when the bytes not covered by any named region are the same (padding, gaps)."""
    if len(a.data) != len(b.data):
        return False
    pos = 0
    for start, end in sorted((off, off + size) for _name, off, size, _kind in a.regions()):
        if start > pos and a.data[pos:start] != b.data[pos:start]:
            return False
        pos = max(pos, end)
    return a.data[pos:] == b.data[pos:]


def path_roots(paths: Iterable[str], depth: int = 3) -> List[str]:
    """Group leaked paths by their first components and return the common directory of each group.

    /Users/runner/work/stats/stats/Kit/a.swift and .../Modules/b.swift give /Users/runner/work/stats/stats/.
    """
    groups: Dict[str, List[List[str]]] = {}
    for p in paths:
        parts = p.split("/")
        # Strip trailing junk after the last plausible path character.
        key = "/".join(parts[: depth + 1])
        groups.setdefault(key, []).append(parts)
    roots = []
    for key, members in sorted(groups.items()):
        common = members[0][:-1]
        for parts in members[1:]:
            parts = parts[:-1]
            i = 0
            while i < len(common) and i < len(parts) and common[i] == parts[i]:
                i += 1
            common = common[:i]
        root = "/".join(common) + "/" if len(common) > 1 else key
        roots.append(root)
    return sorted(set(roots))

"""Compare two app bundles after removing signatures, and explain every difference."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import bundle, images, macho, nib

# Verdicts
IDENTICAL = "identical"
EQUIVALENT = "equivalent"  # only toolchain bookkeeping differs
DIFFERENT = "different"

# Categories of a single difference
CAT_METADATA = "metadata"  # build machine and toolchain bookkeeping (DT* keys, LC_BUILD_VERSION, Assets.car header)
CAT_GENERATED = "generated"  # identical once values the build tools generate (random UUIDs, table order, rendition names) are masked
CAT_INFO = "info"  # other Info.plist values: version, build number, keys written by build scripts
CAT_PATH = "build-path"  # Mach-O whose only changed bytes are embedded build path strings of equal length
CAT_CODE = "code"  # Mach-O content
CAT_RESOURCE = "resource"  # any other file
CAT_STRUCTURE = "structure"  # file present on one side only, or a different file type


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry(path: Path) -> Tuple[str, str]:
    if path.is_symlink():
        return ("symlink", os.readlink(path))
    if path.is_dir():
        return ("dir", "")
    return ("file", sha256(path))


def mode(path: Path) -> int:
    return path.lstat().st_mode & 0o7777


def component_of(rel: str) -> str:
    """The innermost nested bundle that contains rel ("" for the app itself)."""
    parts = rel.split("/")
    best = ""
    for i in range(len(parts) - 1):
        if any(parts[i].endswith(s) for s in bundle.BUNDLE_SUFFIXES):
            best = "/".join(parts[: i + 1])
    return best


def _assets_info(path: Path) -> Optional[list]:
    r = bundle.run(["assetutil", "--info", str(path)])
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def analyze_macho(pa: Path, pb: Path) -> dict:
    sa, sb = macho.parse_file(pa), macho.parse_file(pb)
    archs_a = [s.arch for s in sa]
    archs_b = [s.arch for s in sb]
    detail: dict = {"archs": [archs_a, archs_b], "slices": []}
    by_b = {s.arch: s for s in sb}
    meta_only = sorted(archs_a) == sorted(archs_b)
    paths_only = meta_only
    generated_only = meta_only
    for s in sa:
        other = by_b.get(s.arch)
        if other is None:
            continue
        d = macho.diff_slices(s, other)
        detail["slices"].append(d)
        if (
            not d["identical"]
            and not d.get("metadata_only")
            and not d.get("paths_only")
            and d["regions"]
            and all(r["name"] in macho.STUB_SECTIONS for r in d["regions"])
            and all(c.get("command") in macho.METADATA_COMMANDS for c in d.get("load_commands", []))
            and macho.got_slot_only(s, other, macho.got_binds(pa, s.arch), macho.got_binds(pb, s.arch), d["regions"])
        ):
            d["got_slots_only"] = True
            generated_only = True
        if not d["identical"] and not d.get("metadata_only"):
            meta_only = False
            if not d.get("paths_only"):
                paths_only = False
            if not d.get("got_slots_only"):
                generated_only = False
    if sorted(archs_a) == sorted(archs_b) and all(d["identical"] for d in detail["slices"]):
        # Same slices, different universal header (order or alignment).
        # Every slice is byte for byte the same; only the universal header (slice
        # offsets, alignment padding) differs, which signing and unsigning can change.
        detail["note"] = "same slices, different universal header"
        meta_only, paths_only = True, False
    detail["paths_differ"] = any(d.get("paths_differ") for d in detail["slices"])
    if meta_only:
        category = CAT_METADATA
    elif paths_only:
        category = CAT_PATH
    elif generated_only and any(d.get("got_slots_only") for d in detail["slices"]):
        # Every changed slice only loads another GOT slot bound to the same symbol.
        category = CAT_GENERATED
        detail["note"] = "the linker loads a different GOT slot bound to the same symbol"
    else:
        category = CAT_CODE
    return {"kind": "mach-o", "category": category, "details": detail}


GENERATED_NAME_RE = re.compile(r"_[0-9A-F]{8}-(?:[0-9A-F]{4}-){3}[0-9A-F]{12}-\d+-[0-9A-F]+")


def mask_uuids(obj):
    """Replace every UUID inside strings, recursively."""
    if isinstance(obj, str):
        return nib.UUID_RE.sub(b"<uuid>", obj.encode("utf-8", "surrogateescape")).decode("utf-8", "surrogateescape")
    if isinstance(obj, bytes):
        return nib.UUID_RE.sub(b"<uuid>", obj)
    if isinstance(obj, dict):
        return {mask_uuids(k): mask_uuids(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [mask_uuids(v) for v in obj]
    return obj


def _compare_assets(a: list, b: list) -> dict:
    """Compare two `assetutil --info` listings.

    Renditions that Xcode generates (for example app icon sizes rendered from an .icon
    file) get names ending in -<UUID>-<pid>-<time>, and their SHA1Digest changes with
    the name, so after masking the names the digests of those renditions are ignored.
    Pixel data is not compared byte for byte.
    """
    header = bundle.dict_diff(a[0], b[0]) if isinstance(a[0], dict) and isinstance(b[0], dict) else {}
    if a[1:] == b[1:]:
        return {"category": CAT_METADATA, "header": header, "assets": [len(a) - 1, len(b) - 1], "renditions": "identical"}

    def norm(entries: list) -> list:
        out = []
        for e in entries:
            e = dict(e)
            name = e.get("RenditionName", "")
            masked = GENERATED_NAME_RE.sub("_<generated>", name)
            if masked != name:
                e["RenditionName"] = masked
                e.pop("SHA1Digest", None)
            out.append(e)
        return out

    na, nb = norm(a[1:]), norm(b[1:])
    if na == nb:
        renamed = sum(1 for e in a[1:] if GENERATED_NAME_RE.search(e.get("RenditionName", "")))
        return {
            "category": CAT_GENERATED,
            "header": header,
            "assets": [len(a) - 1, len(b) - 1],
            "renditions": f"same after masking {renamed} generated rendition names (pixel data not compared)",
        }
    changed = []
    for ea, eb in zip(na, nb):
        if ea != eb:
            changed.append({"name": ea.get("RenditionName") or ea.get("Name"), "fields": sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k))})
    return {
        "category": CAT_RESOURCE,
        "header": header,
        "assets": [len(a) - 1, len(b) - 1],
        "renditions": f"{len(changed)} renditions differ after masking generated names",
        "changed": changed[:10],
    }


def _same_but_toolchain(da: bytes, db: bytes, tool_pairs: List[Tuple[str, str]]) -> bool:
    """True when a becomes b by replacing the toolchain version strings (Xcode and SDK builds)."""
    if not tool_pairs:
        return False
    x = da
    for va, vb in tool_pairs:
        x = x.replace(va.encode(), vb.encode())
    return x == db


def analyze_file(rel: str, pa: Path, pb: Path, tool_pairs: Optional[List[Tuple[str, str]]] = None) -> dict:
    name = pa.name
    if macho.is_macho_file(pa) and macho.is_macho_file(pb):
        try:
            return analyze_macho(pa, pb)
        except macho.MachOError as e:
            return {"kind": "mach-o", "category": CAT_CODE, "details": {"error": str(e)}}
    if name == "Info.plist":
        a, b = bundle.read_plist(pa), bundle.read_plist(pb)
        if isinstance(a, dict) and isinstance(b, dict):
            diff = bundle.dict_diff(a, b)
            env = {k: v for k, v in diff.items() if k in bundle.ENV_PLIST_KEYS}
            other = {k: v for k, v in diff.items() if k not in bundle.ENV_PLIST_KEYS}
            if not diff:
                return {"kind": "info-plist", "category": CAT_METADATA, "details": {"note": "same keys and values, different encoding"}}
            category = CAT_METADATA
            if other:
                ma = {k: v for k, v in mask_uuids(a).items() if k not in bundle.ENV_PLIST_KEYS}
                mb = {k: v for k, v in mask_uuids(b).items() if k not in bundle.ENV_PLIST_KEYS}
                category = CAT_GENERATED if ma == mb else CAT_INFO
            return {
                "kind": "info-plist",
                "category": category,
                "details": {"toolchain_keys": env, "other_keys": other},
            }
    if name.endswith(".car"):
        a, b = _assets_info(pa), _assets_info(pb)
        if a and b:
            details = _compare_assets(a, b)
            return {"kind": "asset-catalog", "category": details.pop("category"), "details": details}
    da, db = pa.read_bytes(), pb.read_bytes()
    if nib.is_nib_archive(da) and nib.is_nib_archive(db):
        ex = nib.explain(da, db)
        if ex is not None:
            category = CAT_GENERATED if ex["same_after_masking_uuids"] else CAT_RESOURCE
            return {"kind": "nib", "category": category, "details": ex}
    if bundle.plist_kind(pa) and bundle.plist_kind(pb):
        a, b = bundle.read_plist(pa), bundle.read_plist(pb)
        if a is not None and b is not None:
            if a == b:
                return {"kind": "plist", "category": CAT_METADATA, "details": {"note": "same content, different encoding"}}
            if mask_uuids(a) == mask_uuids(b):
                return {"kind": "plist", "category": CAT_GENERATED, "details": {"note": "same content once UUIDs are masked"}}
            details: dict = {}
            if isinstance(a, dict) and isinstance(b, dict):
                details["keys"] = dict(list(bundle.dict_diff(a, b).items())[:20])
            return {"kind": "plist", "category": CAT_RESOURCE, "details": details}
    if name.endswith(".icns"):
        icon = images.compare_icns(da, db)
        if icon is not None:
            if icon["same_pixels"]:
                return {"kind": "icon", "category": CAT_GENERATED, "details": {"note": "same pixels in every image, different encoding"}}
            return {"kind": "icon", "category": CAT_RESOURCE, "details": icon}
    if _same_but_toolchain(da, db, tool_pairs or []):
        return {"kind": "file", "category": CAT_METADATA, "details": {"note": "differs only in toolchain version strings"}}
    if len(da) == len(db) and nib.UUID_RE.sub(b"<uuid>", da) == nib.UUID_RE.sub(b"<uuid>", db):
        return {"kind": "file", "category": CAT_GENERATED, "details": {"note": "same bytes once UUIDs are masked"}}
    details = {"size": [len(da), len(db)], "differing_bytes": macho.count_differing_bytes(da, db)}
    note = _json_note(da, db, tool_pairs or [])
    if note:
        details["note"] = note
    return {"kind": "file", "category": CAT_RESOURCE, "details": details}


def _json_note(da: bytes, db: bytes, tool_pairs: List[Tuple[str, str]]) -> Optional[str]:
    """For JSON files, say whether they differ only in the order of list elements."""
    try:
        for va, vb in tool_pairs:
            da = da.replace(va.encode(), vb.encode())
        ja, jb = json.loads(da), json.loads(db)
    except ValueError:
        return None

    def canon(x):
        if isinstance(x, dict):
            return {k: canon(v) for k, v in x.items()}
        if isinstance(x, list):
            return sorted((canon(v) for v in x), key=lambda v: json.dumps(v, sort_keys=True))
        return x

    if canon(ja) == canon(jb):
        extra = " and toolchain strings" if tool_pairs else ""
        return f"same JSON once the order of list elements{extra} is ignored"
    return None


def collect_paths(app: Path) -> Dict[str, List[str]]:
    """Leaked absolute paths per Mach-O file."""
    out: Dict[str, List[str]] = {}
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_file() and not p.is_symlink() and macho.is_macho_file(p):
            try:
                paths = sorted({x for s in macho.parse_file(p) for x in s.leaked_paths()})
            except macho.MachOError:
                continue
            if paths:
                out[str(rel)] = paths
    return out


def compare_trees(a: Path, b: Path, tool_pairs: Optional[List[Tuple[str, str]]] = None) -> dict:
    """Compare two already normalized app bundles.

    tool_pairs lists (value in a, value in b) of toolchain strings that differ, such as
    the Xcode build numbers; a file that differs only by those strings is metadata.
    """
    ea = {str(rel): entry(a / rel) for rel in bundle.iter_files(a)}
    eb = {str(rel): entry(b / rel) for rel in bundle.iter_files(b)}
    only_a = sorted(set(ea) - set(eb))
    only_b = sorted(set(eb) - set(ea))
    files: List[dict] = []
    same = 0
    for rel in sorted(set(ea) & set(eb)):
        ta, tb = ea[rel], eb[rel]
        if ta == tb:
            if ta[0] == "file" and mode(a / rel) != mode(b / rel):
                files.append(
                    {
                        "path": rel,
                        "kind": "permissions",
                        "category": CAT_STRUCTURE,
                        "details": {"modes": [oct(mode(a / rel)), oct(mode(b / rel))]},
                    }
                )
                continue
            if ta[0] != "dir":
                same += 1
            continue
        if ta[0] != tb[0]:
            files.append({"path": rel, "kind": "type", "category": CAT_STRUCTURE, "details": {"types": [ta[0], tb[0]]}})
            continue
        if ta[0] == "symlink":
            files.append({"path": rel, "kind": "symlink", "category": CAT_STRUCTURE, "details": {"targets": [ta[1], tb[1]]}})
            continue
        res = analyze_file(rel, a / rel, b / rel, tool_pairs)
        res["path"] = rel
        files.append(res)

    def not_dir_only(paths: List[str], tree: Dict[str, Tuple[str, str]]) -> List[str]:
        return [p for p in paths if tree[p][0] != "dir"]

    only_a_files = not_dir_only(only_a, ea)
    only_b_files = not_dir_only(only_b, eb)
    total = sum(1 for v in ea.values() if v[0] != "dir")
    macho_total = sum(1 for rel, v in ea.items() if v[0] == "file" and macho.is_macho_file(a / rel))
    macho_diff = sum(1 for f in files if f["kind"] == "mach-o")

    # Per component verdicts.
    comps: Dict[str, dict] = {}
    for rel, v in ea.items():
        if v[0] == "dir":
            continue
        c = comps.setdefault(component_of(rel), {"files": 0, "different": [], "only_a": 0, "only_b": 0})
        c["files"] += 1
    for f in files:
        comps.setdefault(component_of(f["path"]), {"files": 0, "different": [], "only_a": 0, "only_b": 0})["different"].append(f["category"])
    for rel in only_a_files:
        comps.setdefault(component_of(rel), {"files": 0, "different": [], "only_a": 0, "only_b": 0})["only_a"] += 1
    for rel in only_b_files:
        comps.setdefault(component_of(rel), {"files": 0, "different": [], "only_a": 0, "only_b": 0})["only_b"] += 1
    components = []
    for name in sorted(comps):
        c = comps[name]
        components.append(
            {
                "component": name or "(app)",
                "files": c["files"],
                "different": len(c["different"]),
                "only_a": c["only_a"],
                "only_b": c["only_b"],
                "verdict": _verdict(c["different"], c["only_a"] + c["only_b"]),
            }
        )

    categories = [f["category"] for f in files]
    # Equivalent is not identical: say exactly how many bytes of the program files differ.
    macho_bytes = {"slices_compared": 0, "slices_of_another_size": 0, "total": 0, **{c: 0 for c in macho.BYTE_CAUSES}}
    for f in files:
        for sl in f["details"].get("slices", []) if f["kind"] == "mach-o" else []:
            if sl.get("identical"):
                continue
            counted = sl.get("bytes")
            if not counted:
                macho_bytes["slices_of_another_size"] += 1
                continue
            macho_bytes["slices_compared"] += 1
            for key in ("total",) + macho.BYTE_CAUSES:
                macho_bytes[key] += counted[key]
    other_files = [f["category"] for f in files if f["kind"] != "mach-o"]
    return {
        "verdict": _verdict(categories, len(only_a_files) + len(only_b_files)),
        "summary": {
            "files": total,
            "identical": same,
            "different": len(files),
            "only_a": len(only_a_files),
            "only_b": len(only_b_files),
            "macho_files": macho_total,
            "macho_different": macho_diff,
            "by_category": {c: categories.count(c) for c in sorted(set(categories))},
            "macho_bytes": macho_bytes,
            "other_files_by_category": {c: other_files.count(c) for c in sorted(set(other_files))},
        },
        "components": components,
        "files": files,
        "only_a": only_a_files,
        "only_b": only_b_files,
    }


def _verdict(categories: List[str], one_side: int) -> str:
    if not categories and not one_side:
        return IDENTICAL
    if not one_side and all(c in (CAT_METADATA, CAT_PATH, CAT_GENERATED) for c in categories):
        return EQUIVALENT
    return DIFFERENT


def explain(result: dict, a_info: dict, b_info: dict, paths_a: Dict[str, List[str]], paths_b: Dict[str, List[str]]) -> List[dict]:
    """Turn the raw differences into a short list of causes, most important first."""
    causes: List[dict] = []
    ta, tb = a_info.get("toolchain", {}), b_info.get("toolchain", {})
    tool_diff = {k: [ta.get(k), tb.get(k)] for k in bundle.ENV_PLIST_KEYS if ta.get(k) != tb.get(k)}
    # The SDK and the linker also sign their work in LC_BUILD_VERSION. That is all a binary
    # built without Xcode (Rust, Go, C++ with make) says about the Apple tools that linked it.
    link_a = {s["arch"]: s.get("build_version") or {} for s in a_info.get("slices") or []}
    link_b = {s["arch"]: s.get("build_version") or {} for s in b_info.get("slices") or []}
    for arch, x in link_a.items():
        y = link_b.get(arch) or {}
        if x and y and (x.get("sdk"), x.get("tools")) != (y.get("sdk"), y.get("tools")):
            tool_diff[f"linked {arch}"] = [
                ", ".join([f"SDK {v.get('sdk')}"] + [f"{t.get('tool')} {t.get('version')}" for t in v.get("tools") or []]) for v in (x, y)
            ]
    if tool_diff:
        causes.append({"id": "toolchain", "text": "Different toolchain or build machine", "evidence": tool_diff})

    all_a = sorted({p for v in paths_a.values() for p in v})
    all_b = sorted({p for v in paths_b.values() for p in v})
    if all_a != all_b:
        causes.append(
            {
                "id": "build-path",
                "text": "Absolute build paths are embedded in the binaries and differ",
                "evidence": {
                    "roots_a": macho.path_roots(all_a),
                    "roots_b": macho.path_roots(all_b),
                    "files_with_paths": [len(paths_a), len(paths_b)],
                },
            }
        )

    info_keys: Dict[str, list] = {}
    for f in result["files"]:
        if f["kind"] == "info-plist" and f["category"] == CAT_INFO:
            for k, v in f["details"].get("other_keys", {}).items():
                info_keys.setdefault(k, v)
    if info_keys:
        causes.append({"id": "info-plist", "text": "Info.plist values differ beyond toolchain keys", "evidence": info_keys})

    if result["only_a"] or result["only_b"]:
        causes.append(
            {
                "id": "files",
                "text": "Some files exist on one side only",
                "evidence": {"only_a": result["only_a"][:20], "only_b": result["only_b"][:20]},
            }
        )

    archs = [f for f in result["files"] if f["kind"] == "mach-o" and sorted(f["details"].get("archs", [[], []])[0]) != sorted(f["details"].get("archs", [[], []])[1])]
    if archs:
        causes.append(
            {
                "id": "architectures",
                "text": "Different architectures in some binaries",
                "evidence": {f["path"]: f["details"]["archs"] for f in archs[:10]},
            }
        )

    code = [f for f in result["files"] if f["category"] == CAT_CODE]
    deltas = set()
    by_delta: Dict[int, int] = {}
    explained = 0
    for f in code:
        x86 = [sl for sl in f["details"].get("slices", []) if sl.get("arch") == "x86_64"]
        if x86 and "edx_immediates" in x86[0]:
            deltas.update(x86[0]["edx_immediates"]["deltas"])
            for d, n in (x86[0]["edx_immediates"].get("by_delta") or {}).items():
                by_delta[int(d)] = by_delta.get(int(d), 0) + n
            explained += 1
    if code and explained == len(code) and len(deltas) > 1:
        # Several build folders with other lengths: the app's sources, its local packages, the packages in DerivedData.
        d = max(by_delta, key=lambda k: by_delta[k]) if by_delta else sorted(deltas)[0]
        causes.append(
            {
                "id": "path-length",
                "text": "In x86_64, the only code differences are `mov edx, imm32` operands, and they differ by "
                + ", ".join(f"{k} ({v} times)" for k, v in sorted(by_delta.items(), key=lambda kv: -kv[1]))
                + f": source paths of several folders have other lengths in {labels_hint(result)[0]} "
                "(Swift passes the source path length to swift_isEscapingClosureAtFileLocation). The folders are the source root, "
                "and usually the DerivedData folder that holds the Swift packages; rebuild with matching lengths (--root-length, --derived-length)",
                "evidence": {"files": [f["path"] for f in code], "delta": d, "deltas": {str(k): v for k, v in sorted(by_delta.items())}},
            }
        )
    if code and explained == len(code) and len(deltas) == 1:
        d = deltas.pop()
        causes.append(
            {
                "id": "path-length",
                "text": f"In x86_64, the only code differences are `mov edx, imm32` operands that all differ by {d}: "
                f"the source paths of {labels_hint(result)[0]} are {d} characters "
                + ("longer" if d > 0 else "shorter")
                + " (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). "
                "Rebuild with a source root of matching length (--root-length)",
                "evidence": {"files": [f["path"] for f in code], "delta": d},
            }
        )
    if code:
        ev = {}
        for f in code[:15]:
            regions = set()
            for s in f["details"].get("slices", []):
                for r in s.get("regions", []):
                    regions.add(r["name"])
            ev[f["path"]] = sorted(regions)[:12]
        with_paths = sum(1 for f in code if f["details"].get("paths_differ"))
        causes.append(
            {
                "id": "code",
                "text": f"{len(code)} Mach-O files differ in content ({with_paths} of them also embed different paths)",
                "evidence": ev,
            }
        )

    path_macho = [f["path"] for f in result["files"] if f["category"] == CAT_PATH]
    if path_macho:
        causes.append(
            {
                "id": "build-path-strings",
                "text": "Mach-O files whose only changed bytes are embedded build paths of the same length",
                "evidence": path_macho[:20],
            }
        )

    meta_macho = [f["path"] for f in result["files"] if f["kind"] == "mach-o" and f["category"] == CAT_METADATA]
    if meta_macho:
        causes.append(
            {
                "id": "macho-metadata",
                "text": "Mach-O files that differ only in UUID or build version load commands",
                "evidence": meta_macho[:20],
            }
        )

    generated = [f["path"] for f in result["files"] if f["category"] == CAT_GENERATED]
    if generated:
        causes.append(
            {
                "id": "generated",
                "text": "Files that are the same once values generated at build time are masked "
                "(storyboard UUIDs, nib table order, asset rendition names)",
                "evidence": generated[:20],
            }
        )

    nibs = [f for f in result["files"] if f["kind"] == "nib" and f["category"] != CAT_GENERATED]
    if nibs:
        causes.append(
            {
                "id": "nibs",
                "text": f"{len(nibs)} compiled nibs differ in their object graph",
                "evidence": {f["path"]: f["details"].get("first_difference") for f in nibs[:10]},
            }
        )

    for hint, text in (
        ("scroll-bars", "compiled nibs differ in the layout of a scroll view (a corner view present on one side only, or a size 15 to 17 points apart): "
         "ibtool compiles in the scroll bar preference of the build machine (System Settings > Appearance > Show scroll bars). Not a proof: rebuild with the release machine's preference to check"),
        ("locale", "compiled nibs hold the decimal and grouping separators in swapped places: ibtool compiles number formatters "
         "with the region of the build machine (decimal point or decimal comma). Not a proof: rebuild with the release machine's region to check"),
    ):
        hit = [f["path"] for f in nibs if hint in (f["details"].get("hints") or [])]
        if hit:
            causes.append({"id": hint, "text": f"{len(hit)} {text}", "evidence": hit[:10]})

    assets = [f for f in result["files"] if f["kind"] == "asset-catalog" and f["category"] != CAT_GENERATED]
    if assets:
        causes.append(
            {
                "id": "assets",
                "text": "Asset catalogs differ" + (" only in their header" if all(f["category"] == CAT_METADATA for f in assets) else " in their renditions"),
                "evidence": {f["path"]: f["details"] for f in assets[:5]},
            }
        )

    icons = [f for f in result["files"] if f["kind"] == "icon" and f["category"] == CAT_RESOURCE]
    if icons:
        causes.append(
            {
                "id": "icons",
                "text": "Icon images differ in their pixels (rendered at build time)",
                "evidence": {
                    f["path"]: [
                        f"{i['element']}: {i.get('pixels_different')} of {i.get('pixels')} pixels, largest difference {i.get('largest_difference')} of 255"
                        for i in f["details"]["images"]
                        if "pixels" in i
                    ]
                    for f in icons[:5]
                },
            }
        )

    other = [f for f in result["files"] if f["category"] == CAT_RESOURCE and f["kind"] not in ("asset-catalog", "nib", "icon")]
    if other:
        causes.append(
            {
                "id": "resources",
                "text": f"{len(other)} other files differ",
                "evidence": [f["path"] for f in other[:20]],
            }
        )
    return causes


def labels_hint(result: dict) -> Tuple[str, str]:
    return tuple(result.get("labels") or ("a", "b"))  # type: ignore[return-value]


def collect_code_directories(app: Path) -> Dict[str, Dict[str, dict]]:
    """CodeDirectory of every signed Mach-O slice, before signatures are removed."""
    out: Dict[str, Dict[str, dict]] = {}
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_symlink() or not p.is_file() or not macho.is_macho_file(p):
            continue
        try:
            for sl in macho.parse_file(p):
                cd = macho.code_directory(sl)
                if cd and cd["page_size"]:
                    out.setdefault(str(rel), {})[sl.arch] = cd
        except macho.MachOError:
            continue
    return out


def check_signed_pages(cds: Dict[str, Dict[str, dict]], other: Path) -> dict:
    """Recompute the page hashes signed on one side over the unsigned files of the other side."""
    per_file = []
    totals = {"slices": 0, "header_pages": 0, "header_pages_matching": 0, "other_pages": 0, "other_pages_matching": 0}
    for rel, by_arch in sorted(cds.items()):
        p = other / rel
        if not p.is_file() or not macho.is_macho_file(p):
            continue
        try:
            slices = {sl.arch: sl for sl in macho.parse_file(p)}
        except macho.MachOError:
            continue
        for arch, cd in sorted(by_arch.items()):
            sl = slices.get(arch)
            if sl is None:
                continue
            r = macho.signed_page_matches(cd, sl.data, sl.header_size + sl.sizeofcmds)
            r.update({"path": rel, "arch": arch})
            per_file.append(r)
            totals["slices"] += 1
            totals["header_pages"] += r["header_pages"]
            totals["header_pages_matching"] += r["header_pages_matching"]
            totals["other_pages"] += r["other_pages"]
            totals["other_pages_matching"] += r["other_pages_matching"]
    totals["files"] = len({r["path"] for r in per_file})
    totals["per_slice"] = per_file
    return totals


def compare(a: str, b: str, labels: Tuple[str, str] = ("a", "b"), keep: Optional[str] = None) -> dict:
    """Compare two inputs (.app, .zip or .dmg)."""
    tmp = tempfile.mkdtemp(prefix="rebild-compare-")
    try:
        sides = []
        for label, src in zip(labels, (a, b)):
            with bundle.open_input(src) as opened:
                info = bundle.inspect_app(opened.app)
                info["input"] = {"path": str(opened.source), "container": opened.container}
                info["input"].update(opened.extra)
                dest = Path(tmp) / label / opened.app.name
                dest.parent.mkdir(parents=True)
                bundle.copy_tree(opened.app, dest)
            cds = collect_code_directories(dest)
            norm = bundle.strip_signatures(dest)
            sides.append((label, info, dest, norm, cds))
        (la, ia, da, na, cda), (lb, ib, db, nb, cdb) = sides
        ta, tb = ia.get("toolchain", {}), ib.get("toolchain", {})
        tool_pairs = sorted(
            {(str(ta[k]), str(tb[k])) for k in ("DTXcodeBuild", "DTSDKBuild", "DTPlatformBuild", "BuildMachineOSBuild")
             if ta.get(k) and tb.get(k) and ta[k] != tb[k]},
            key=lambda x: -len(x[0]),
        )
        result = compare_trees(da, db, tool_pairs)
        result["labels"] = [la, lb]
        pa, pb = collect_paths(da), collect_paths(db)
        report = {
            "tool": "rebild",
            "command": "compare",
            "labels": [la, lb],
            "a": ia,
            "b": ib,
            "normalization": {la: na, lb: nb},
            "verdict": result["verdict"],
            "causes": explain(result, ia, ib, pa, pb),
            # Page hashes signed in a (and in b), recomputed over the other side's unsigned files.
            "signed_pages": {la: check_signed_pages(cda, db), lb: check_signed_pages(cdb, da)},
            **{k: v for k, v in result.items() if k != "verdict"},
        }
        if keep:
            Path(keep).mkdir(parents=True, exist_ok=True)
            for label, _info, dest, _n, _cd in sides:
                target = Path(keep) / label
                if target.exists():
                    shutil.rmtree(target)
                bundle.copy_tree(dest.parent, target)
        return report
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

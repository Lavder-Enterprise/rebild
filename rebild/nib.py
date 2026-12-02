"""Reader for compiled nibs in the NIBArchive format (what ibtool writes for storyboards).

The archive is a table of objects, keys, values and class names. Two archives can encode
the same object graph in a different order, and storyboards get identifiers that ibtool
generates at random. canonical() walks the graph from the root object and returns a
representation that does not depend on the table order; UUIDs can be masked.
"""

from __future__ import annotations

import re
import struct
from typing import List, Optional, Tuple

MAGIC = b"NIBArchive"
UUID_RE = re.compile(rb"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}")


class NibError(Exception):
    pass


def is_nib_archive(data: bytes) -> bool:
    return data.startswith(MAGIC)


def _varint(data: bytes, pos: int) -> Tuple[int, int]:
    """NIBArchive varints: 7 bits per byte, little endian, the high bit marks the last byte."""
    result = shift = 0
    while True:
        if pos >= len(data):
            raise NibError("truncated varint")
        b = data[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if b & 0x80:
            return result, pos
        shift += 7


def parse(data: bytes):
    if not is_nib_archive(data) or len(data) < 50:
        raise NibError("not a NIBArchive")
    (obj_count, obj_off, key_count, key_off, val_count, val_off, cls_count, cls_off) = struct.unpack_from("<8I", data, 18)

    keys: List[bytes] = []
    pos = key_off
    for _ in range(key_count):
        n, pos = _varint(data, pos)
        keys.append(data[pos : pos + n])
        pos += n

    classes: List[bytes] = []
    pos = cls_off
    for _ in range(cls_count):
        n, pos = _varint(data, pos)
        extra, pos = _varint(data, pos)
        pos += 4 * extra
        classes.append(data[pos : pos + n].rstrip(b"\0"))
        pos += n

    values: List[Tuple[int, int, object]] = []
    pos = val_off
    for _ in range(val_count):
        key, pos = _varint(data, pos)
        if pos >= len(data):
            raise NibError("truncated value")
        typ = data[pos]
        pos += 1
        if typ == 0:
            v: object = data[pos]
            pos += 1
        elif typ == 1:
            (v,) = struct.unpack_from("<h", data, pos)
            pos += 2
        elif typ == 2:
            (v,) = struct.unpack_from("<i", data, pos)
            pos += 4
        elif typ == 3:
            (v,) = struct.unpack_from("<q", data, pos)
            pos += 8
        elif typ == 4:
            v = False
        elif typ == 5:
            v = True
        elif typ == 6:
            (v,) = struct.unpack_from("<f", data, pos)
            pos += 4
        elif typ == 7:
            (v,) = struct.unpack_from("<d", data, pos)
            pos += 8
        elif typ == 8:
            n, pos = _varint(data, pos)
            v = data[pos : pos + n]
            pos += n
        elif typ == 9:
            v = None
        elif typ == 10:
            (v,) = struct.unpack_from("<I", data, pos)
            pos += 4
        else:
            raise NibError(f"unknown value type {typ}")
        values.append((key, typ, v))

    objects: List[Tuple[int, int, int]] = []
    pos = obj_off
    for _ in range(obj_count):
        c, pos = _varint(data, pos)
        first, pos = _varint(data, pos)
        count, pos = _varint(data, pos)
        objects.append((c, first, count))
    return keys, classes, values, objects


def canonical(data: bytes, mask_uuids: bool = False) -> List[str]:
    """One line per object and value, in depth-first order from the root object."""
    keys, classes, values, objects = parse(data)
    seen = {}
    lines: List[str] = []

    def fmt(v: object) -> str:
        if isinstance(v, bytes):
            if mask_uuids:
                v = UUID_RE.sub(b"<uuid>", v)
            return "data:" + v.hex() if any(b < 32 and b not in (9, 10, 13) for b in v) else "str:" + v.decode("utf-8", "replace")
        return repr(v)

    stack = [(0, 0)]
    while stack:
        idx, depth = stack.pop()
        if idx in seen:
            continue
        if idx >= len(objects):
            raise NibError("object reference out of range")
        seen[idx] = len(seen)
        c, first, count = objects[idx]
        lines.append(f"{'  ' * depth}#{seen[idx]} {classes[c].decode('utf-8', 'replace') if c < len(classes) else c}")
        children = []
        for key, typ, v in values[first : first + count]:
            name = keys[key].decode("utf-8", "replace") if key < len(keys) else str(key)
            if typ == 10:
                if v in seen:
                    lines.append(f"{'  ' * depth}  {name} -> #{seen[v]}")
                else:
                    lines.append(f"{'  ' * depth}  {name} -> (child)")
                    children.append(v)
            else:
                lines.append(f"{'  ' * depth}  {name} = {fmt(v)}")
        for child in reversed(children):
            stack.append((child, depth + 1))
    return lines


# NSIBObjectData tables that ibtool fills from hash tables: their order is not stable.
UNORDERED_KEYS = {"NSConnections", "NSAccessibilityConnectors", "NSVisibleWindows"}
# Parallel arrays that form a map: (object -> parent object) must keep its pairs.
PAIRED_KEYS = {"NSObjectsKeys": "NSObjectsValues"}
# Object -> oid tables: the oids are arbitrary numbers, compared as multisets.
OID_KEYS = {"NSOidsKeys", "NSOidsValues", "NSAccessibilityOidsKeys", "NSAccessibilityOidsValues"}


def fingerprint(data: bytes, mask_uuids: bool = True, rounds: int = 8) -> Tuple[str, List[str]]:
    """Order-insensitive fingerprint of the object graph (Weisfeiler-Lehman refinement).

    Values inside an object keep their order, except the NSIBObjectData tables listed
    above, which are compared as multisets. Two nibs with the same fingerprint have the
    same objects, values and references up to the order of those tables (this is
    strong evidence, not a proof, of the same graph).
    """
    import hashlib

    keys, classes, values, objects = parse(data)
    kname = [k.decode("utf-8", "replace") for k in keys]

    def prim(v: object) -> str:
        if isinstance(v, bytes):
            return "b:" + (UUID_RE.sub(b"<uuid>", v) if mask_uuids else v).hex()
        return repr(v)

    def elements(idx: int) -> List[int]:
        _c, first, count = objects[idx]
        return [v for k, t, v in values[first : first + count] if t == 10 and kname[k] == "UINibEncoderEmptyKey"]

    def h(s: str) -> str:
        return hashlib.sha1(s.encode("utf-8", "surrogateescape")).hexdigest()[:16]

    # The arrays that hold those tables are themselves compared as multisets.
    unordered_arrays = set()
    for c, first, count in objects:
        if c < len(classes) and classes[c] == b"NSIBObjectData":
            for k, t, v in values[first : first + count]:
                name = kname[k]
                if t == 10 and (name in UNORDERED_KEYS or name in OID_KEYS or name in PAIRED_KEYS or name in PAIRED_KEYS.values()):
                    unordered_arrays.add(v)

    label = [h(classes[c].decode("utf-8", "replace") if c < len(classes) else str(c)) for c, _f, _n in objects]
    for _ in range(rounds):
        new = []
        for idx, (c, first, count) in enumerate(objects):
            cls = classes[c].decode("utf-8", "replace") if c < len(classes) else str(c)
            parts = [cls]
            vals = values[first : first + count]
            if cls == "NSIBObjectData":
                refs = {kname[k]: v for k, t, v in vals if t == 10}
                for k, t, v in vals:
                    name = kname[k]
                    if t == 10 and name in UNORDERED_KEYS:
                        parts.append(name + "=" + ",".join(sorted(label[e] for e in elements(v))))
                    elif t == 10 and name in PAIRED_KEYS and PAIRED_KEYS[name] in refs:
                        ks, vs = elements(v), elements(refs[PAIRED_KEYS[name]])
                        parts.append(name + "=" + ",".join(sorted(label[x] + ":" + label[y] for x, y in zip(ks, vs))))
                    elif t == 10 and name in PAIRED_KEYS.values():
                        continue
                    elif t == 10 and name in OID_KEYS:
                        parts.append(name + "=" + ",".join(sorted(label[e] for e in elements(v))))
                    else:
                        parts.append(name + "=" + (label[v] if t == 10 else prim(v)))
            elif idx in unordered_arrays:
                parts += sorted(kname[k] + "=" + (label[v] if t == 10 else prim(v)) for k, t, v in vals)
            else:
                for k, t, v in vals:
                    parts.append(kname[k] + "=" + (label[v] if t == 10 else prim(v)))
            new.append(h("|".join(parts)))
        label = new
    return label[0] if label else "", sorted(label)


SEPARATORS = {".", ",", "'", "\u2019", " ", "\u00a0", "\u202f"}
_NUMBER_RE = re.compile(r"-?\d+(?:\.\d+)?")


def hints(ma: List[str], mb: List[str]) -> List[str]:
    """Settings of the build machine that would explain how two object graphs differ.

    "scroll-bars": one side has a scroll view corner view the other lacks, or a size differs
    by the width of a scroll bar (15 or 17 points). ibtool lays out scroll views with the
    scroll bar preference of the machine it runs on (System Settings > Appearance).
    "locale": the same separator strings appear in another order: number formatters are
    compiled with the decimal and grouping separators of the build machine's region.
    A hint names a cause to check; it is not a proof and does not change the verdict.
    """
    out = []

    def count(lines: List[str], key: str) -> int:
        return sum(1 for line in lines if line.strip().startswith(key))

    def strings(lines: List[str]) -> List[str]:
        return [line.split("= str:", 1)[1] for line in lines if "= str:" in line]

    sa, sb = strings(ma), strings(mb)
    sizes_a = sorted(s for s in set(sa) - set(sb) if s.startswith("{"))
    sizes_b = sorted(s for s in set(sb) - set(sa) if s.startswith("{"))
    by_width = any(
        abs(float(x) - float(y)) in (15.0, 17.0)
        for p, q in zip(sizes_a, sizes_b)
        for x, y in zip(_NUMBER_RE.findall(p), _NUMBER_RE.findall(q))
    )
    if count(ma, "NSCornerView ->") != count(mb, "NSCornerView ->") or by_width:
        out.append("scroll-bars")
    seps_a, seps_b = [s for s in sa if s in SEPARATORS], [s for s in sb if s in SEPARATORS]
    if seps_a != seps_b and sorted(seps_a) == sorted(seps_b):
        out.append("locale")
    return out


def explain(a: bytes, b: bytes) -> Optional[dict]:
    """Classify the difference between two nibs, or None if either is not a NIBArchive."""
    try:
        ca, cb = canonical(a), canonical(b)
        if ca == cb:
            return {"same_graph": True, "same_after_masking_uuids": True, "note": "same object graph, different order in the archive"}
        ma, mb = canonical(a, mask_uuids=True), canonical(b, mask_uuids=True)
        if ma == mb:
            return {"same_graph": False, "same_after_masking_uuids": True, "note": "same object graph except identifiers generated at build time (UUIDs)"}
        if fingerprint(a) == fingerprint(b):
            return {
                "same_graph": False,
                "same_after_masking_uuids": True,
                "note": "same objects, values and references once UUIDs are masked; ibtool wrote the "
                "connection and object tables in a different order",
            }
        first = next((i for i, (x, y) in enumerate(zip(ma, mb)) if x != y), min(len(ma), len(mb)))
        return {
            "same_graph": False,
            "same_after_masking_uuids": False,
            "objects": [sum(1 for l in ma if l.lstrip().startswith("#")), sum(1 for l in mb if l.lstrip().startswith("#"))],
            "first_difference": [ma[first] if first < len(ma) else None, mb[first] if first < len(mb) else None],
            "hints": hints(ma, mb),
        }
    except (NibError, struct.error, IndexError):
        return None

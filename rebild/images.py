"""Compare icon files by their pixels: .icns containers and the PNG images inside them.

Two icons can hold the same picture in different bytes (another compressor setting, other
metadata) or pictures that differ slightly because they were rendered on another machine.
Pure Python: zlib is in the standard library.
"""

from __future__ import annotations

import struct
import zlib
from typing import Dict, List, Optional, Tuple

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class ImageError(Exception):
    pass


def icns_entries(data: bytes) -> Dict[str, bytes]:
    """The elements of an .icns file: {type code: data}."""
    if data[:4] != b"icns":
        raise ImageError("not an icns file")
    out: Dict[str, bytes] = {}
    pos = 8
    while pos + 8 <= len(data):
        kind = data[pos : pos + 4].decode("latin-1")
        (size,) = struct.unpack(">I", data[pos + 4 : pos + 8])
        if size < 8:
            break
        out[kind] = data[pos + 8 : pos + size]
        pos += size
    return out


def png_pixels(data: bytes) -> Tuple[int, int, int, bytes]:
    """Decode a PNG to (width, height, channels, raw samples). 8-bit, not interlaced, no palette."""
    if data[:8] != PNG_MAGIC:
        raise ImageError("not a PNG")
    pos = 8
    idat = []
    header = None
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + length]
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + length
    if header is None:
        raise ImageError("PNG without header")
    width, height, depth, color, _comp, _filt, interlace = header
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace:
        raise ImageError("unsupported PNG variant")
    raw = zlib.decompress(b"".join(idat))
    stride = width * channels
    out = bytearray()
    prev = bytearray(stride)
    pos = 0
    for _ in range(height):
        f = raw[pos]
        line = bytearray(raw[pos + 1 : pos + 1 + stride])
        pos += 1 + stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[i] = (line[i] + pred) & 0xFF
        elif f != 0:
            raise ImageError("bad PNG filter")
        out += line
        prev = line
    return width, height, channels, bytes(out)


def compare_png(a: bytes, b: bytes) -> dict:
    wa, ha, ca, pa = png_pixels(a)
    wb, hb, cb, pb = png_pixels(b)
    if (wa, ha, ca) != (wb, hb, cb):
        return {"same_pixels": False, "size": [[wa, ha, ca], [wb, hb, cb]]}
    if pa == pb:
        return {"same_pixels": True, "size": [wa, ha]}
    diffs = [abs(x - y) for x, y in zip(pa, pb) if x != y]
    pixels = sum(1 for i in range(0, len(pa), ca) if pa[i : i + ca] != pb[i : i + ca])
    return {
        "same_pixels": False,
        "size": [wa, ha],
        "pixels_different": pixels,
        "pixels": wa * ha,
        "largest_difference": max(diffs),
        "mean_difference": round(sum(diffs) / len(diffs), 2),
    }


def compare_icns(a: bytes, b: bytes) -> Optional[dict]:
    """Compare two .icns files image by image. None when they cannot be read."""
    try:
        ea, eb = icns_entries(a), icns_entries(b)
    except ImageError:
        return None
    images: List[dict] = []
    same = set(ea) == set(eb)
    for kind in sorted(set(ea) & set(eb)):
        da, db = ea[kind], eb[kind]
        if da == db:
            continue
        if da[:8] == PNG_MAGIC and db[:8] == PNG_MAGIC:
            try:
                r = compare_png(da, db)
            except (ImageError, zlib.error, IndexError):
                r = {"same_pixels": False, "note": "could not decode"}
        else:
            r = {"same_pixels": False, "note": "not PNG data"}
        r["element"] = kind
        images.append(r)
        if not r["same_pixels"]:
            same = False
    return {
        "elements": [sorted(ea), sorted(eb)],
        "same_pixels": same,
        "images": images,
        "largest_difference": max((i.get("largest_difference", 0) for i in images), default=0),
    }

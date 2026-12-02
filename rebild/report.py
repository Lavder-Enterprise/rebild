"""Markdown rendering of rebild reports."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List

VERDICT_TEXT = {
    "identical": "identical: every file is byte for byte the same after removing signatures",
    "equivalent": "equivalent, not identical: no code differs, but some bytes do; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time",
    "different": "different: see the causes below",
}


def _esc(v) -> str:
    s = str(v)
    return s.replace("|", "\\|").replace("\n", " ")


def _table(header: List[str], rows: List[List]) -> List[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(_esc(c) for c in r) + " |")
    return out


def _sig(info: dict) -> str:
    sig = info.get("signature", {})
    if not sig.get("signed"):
        return "not signed"
    auth = (sig.get("authority") or [sig.get("signature", "signed")])[0]
    team = sig.get("team")
    return f"{auth}" + (f" (team {team})" if team and team not in auth else "")


def side_table(a: dict, b: dict, labels) -> List[str]:
    ta, tb = a.get("toolchain", {}), b.get("toolchain", {})
    rows = [
        ["Input", a.get("input", {}).get("path", ""), b.get("input", {}).get("path", "")],
        ["Version", f"{a.get('version')} ({a.get('build')})", f"{b.get('version')} ({b.get('build')})"],
        ["Xcode (DTXcode / DTXcodeBuild)", f"{ta.get('DTXcode')} / {ta.get('DTXcodeBuild')}", f"{tb.get('DTXcode')} / {tb.get('DTXcodeBuild')}"],
        ["SDK (DTSDKBuild)", ta.get("DTSDKBuild"), tb.get("DTSDKBuild")],
        ["Build machine (BuildMachineOSBuild)", ta.get("BuildMachineOSBuild"), tb.get("BuildMachineOSBuild")],
        ["Architectures", " ".join(a.get("archs", [])), " ".join(b.get("archs", []))],
        ["Signature", _sig(a), _sig(b)],
        ["Notarization ticket", "yes" if a.get("notarization_ticket") else "no", "yes" if b.get("notarization_ticket") else "no"],
        [
            "Gatekeeper (codesign / spctl / stapler)",
            " / ".join(a.get("gatekeeper", {}).values()) or "not signed",
            " / ".join(b.get("gatekeeper", {}).values()) or "not signed",
        ],
        ["Nested bundles", len(a.get("nested_bundles", [])), len(b.get("nested_bundles", []))],
        ["Mach-O files", len(a.get("macho_files", [])), len(b.get("macho_files", []))],
        [
            "Build path roots in the main binary",
            ", ".join(a.get("leaked_paths", {}).get("roots", [])) or "none",
            ", ".join(b.get("leaked_paths", {}).get("roots", [])) or "none",
        ],
    ]
    return _table(["", labels[0], labels[1]], rows)


def _file_detail(f: dict) -> str:
    d = f.get("details", {})
    kind = f["kind"]
    if kind == "mach-o":
        parts = []
        if "error" in d:
            return d["error"]
        archs = d.get("archs", [[], []])
        if sorted(archs[0]) != sorted(archs[1]):
            parts.append(f"archs {' '.join(archs[0])} vs {' '.join(archs[1])}")
        for s in d.get("slices", []):
            if s["identical"]:
                parts.append(f"{s['arch']}: same")
                continue
            names = [r["name"] for r in s.get("regions", [])]
            lcs = [c.get("command", c.get("kind")) for c in s.get("load_commands", [])]
            txt = f"{s['arch']}: {s['size'][0]} vs {s['size'][1]} bytes"
            if names:
                shown = ", ".join(names[:6]) + (f" and {s['regions_changed'] - 6} more" if s["regions_changed"] > 6 else "")
                txt += f"; changed {shown}"
            if lcs:
                txt += f"; load commands {', '.join(sorted(set(lcs)))}"
            if s.get("paths_differ"):
                txt += f"; paths {s['paths'][0]} vs {s['paths'][1]}"
            parts.append(txt)
        if d.get("note"):
            parts.append(d["note"])
        return " / ".join(parts)
    if kind == "info-plist":
        if "note" in d:
            return d["note"]
        keys = list(d.get("toolchain_keys", {})) + list(d.get("other_keys", {}))
        return "keys: " + ", ".join(keys)
    if kind == "asset-catalog":
        txt = f"header keys {', '.join(d.get('header', {})) or 'none'}; {d.get('renditions')}"
        if d.get("changed"):
            txt += ": " + ", ".join(f"{c['name']} ({', '.join(c['fields'])})" for c in d["changed"][:4])
        return txt
    if kind == "icon":
        if "note" in d:
            return d["note"]
        parts = [f"{i['element']} {i['pixels_different']} of {i['pixels']} pixels differ (largest difference {i['largest_difference']} of 255)" for i in d["images"] if "pixels" in i]
        return "; ".join(parts) or "images differ"
    if kind == "nib":
        if "note" in d:
            return d["note"]
        fd = d.get("first_difference") or [None, None]
        return f"objects {d.get('objects')}; first difference: {fd[0]} / {fd[1]}"
    if kind == "plist":
        return d.get("note") or ("keys: " + ", ".join(d.get("keys", {})))
    if kind in ("symlink",):
        return " vs ".join(d.get("targets", []))
    if kind == "type":
        return " vs ".join(d.get("types", []))
    if kind == "permissions":
        return "file mode " + " vs ".join(d.get("modes", []))
    if "size" in d:
        txt = f"{d['size'][0]} vs {d['size'][1]} bytes, {d.get('differing_bytes')} bytes differ"
        return txt + (f"; {d['note']}" if d.get("note") else "")
    return d.get("note", "")


def bytes_line(s: dict) -> List[str]:
    """The differing bytes of the Mach-O files by cause, and the other differing files by category."""
    mb = s.get("macho_bytes")
    if mb is None:
        return []
    same = s["macho_files"] - s["macho_different"]
    out = f"Mach-O files, byte for byte after removing signatures: {same} of {s['macho_files']} identical."
    if s["macho_different"]:
        out += (
            f" In the other {s['macho_different']}, {mb['total']} bytes differ: {mb['uuid']} in LC_UUID, {mb['build-version']} in other load commands "
            f"that record the build, {mb['build-path']} inside build path strings, {mb['other']} anywhere else."
        )
        if mb["slices_of_another_size"]:
            out += f" {mb['slices_of_another_size']} slices have another size on the two sides and are not counted: their bytes do not correspond."
    other = s.get("other_files_by_category") or {}
    out += " Other files that differ: " + (", ".join(f"{v} {k}" for k, v in other.items()) or "none") + "."
    return [out, ""]


def compare_md(r: dict, title: str = "") -> List[str]:
    la, lb = r["labels"]
    s = r["summary"]
    out = []
    if title:
        out += [f"# {title}", ""]
    out += [f"**Verdict: {VERDICT_TEXT[r['verdict']]}**", ""]
    out += side_table(r["a"], r["b"], (la, lb)) + [""]
    out += [
        "## Summary",
        "",
        f"{s['files']} files in {la}. {s['identical']} identical, {s['different']} different, "
        f"{s['only_a']} only in {la}, {s['only_b']} only in {lb}. "
        f"Mach-O: {s['macho_different']} of {s['macho_files']} differ. "
        f"Categories: {', '.join(f'{k} {v}' for k, v in s['by_category'].items()) or 'none'}.",
        "",
    ] + bytes_line(s) + [
        f"Removed before comparing: {r['normalization'][la]['signatures_removed']} signatures in {la}, "
        f"{r['normalization'][lb]['signatures_removed']} in {lb}; files "
        f"{', '.join(r['normalization'][la]['files_removed']) or 'none'} ({la}) and "
        f"{', '.join(r['normalization'][lb]['files_removed']) or 'none'} ({lb}).",
        "",
    ]
    sp = r.get("signed_pages", {})
    for side, other in ((la, lb), (lb, la)):
        t = sp.get(side)
        if t and t.get("slices"):
            out += [
                f"Signed pages: the code signatures in {side} hash {t['header_pages'] + t['other_pages']} pages of "
                f"{t['slices']} binary slices. Recomputed over {other}: {t['other_pages_matching']} of the "
                f"{t['other_pages']} pages after the load commands match, and {t['header_pages_matching']} of the "
                f"{t['header_pages']} pages that hold the header and load commands (signing changes those).",
                "",
            ]
    fails = r["normalization"][la]["failures"] + r["normalization"][lb]["failures"]
    if fails:
        out += ["Signature removal failed for: " + ", ".join(f["path"] for f in fails), ""]
    if r["causes"]:
        out += ["## Causes", ""]
        for i, c in enumerate(r["causes"], 1):
            out.append(f"{i}. **{c['id']}**: {c['text']}")
            ev = c.get("evidence")
            if ev:
                out.append("")
                out.append("   ```")
                for line in json.dumps(ev, indent=2, default=str).splitlines()[:40]:
                    out.append("   " + line)
                out.append("   ```")
        out.append("")
    out += ["## Components", ""]
    out += _table(
        ["Component", "Files", "Different", f"Only {la}", f"Only {lb}", "Verdict"],
        [[c["component"], c["files"], c["different"], c["only_a"], c["only_b"], c["verdict"]] for c in r["components"]],
    )
    out.append("")
    if r["files"]:
        out += ["## Differing files", ""]
        out += _table(["File", "Kind", "Category", "Detail"], [[f["path"], f["kind"], f["category"], _file_detail(f)] for f in r["files"]])
        out.append("")
    for side, label in (("only_a", la), ("only_b", lb)):
        if r[side]:
            out += [f"## Only in {label}", ""] + [f"- `{p}`" for p in r[side]] + [""]
    return out


def inspect_md(r: dict) -> List[str]:
    t = r.get("toolchain", {})
    rows = [
        ["Input", f"{r['input']['path']} ({r['input']['container']})"],
        ["Bundle", f"{r['name']} {r.get('bundle_id')}"],
        ["Version", f"{r.get('version')} ({r.get('build')})"],
        ["Minimum macOS", r.get("minimum_os")],
    ]
    rows += [[k, v] for k, v in t.items()]
    rows += [
        ["Architectures", " ".join(r.get("archs", []))],
        ["Signature", _sig(r)],
        ["Hardened runtime / flags", r.get("signature", {}).get("flags", "")],
        ["Signing timestamp", r.get("signature", {}).get("timestamp", "")],
        ["Notarization ticket stapled", "yes" if r.get("notarization_ticket") else "no"],
        ["Build path roots in the main binary", ", ".join(r.get("leaked_paths", {}).get("roots", [])) or "none"],
    ]
    if "dmg_signature" in r["input"]:
        rows.append(["Disk image signature", _sig({"signature": r["input"]["dmg_signature"]})])
        rows.append(["Disk image contents", ", ".join(r["input"].get("dmg_items", []))])
    for k, v in r.get("gatekeeper", {}).items():
        rows.append([{"codesign_verify": "codesign --verify --deep --strict", "spctl": "spctl --assess", "stapler": "stapler validate"}[k], v])
    for arch, h in r.get("cdhash", {}).items():
        rows.append([f"CDHash ({arch})", h])
    out = [f"# {r['name']}", ""] + _table(["", ""], rows) + [""]
    for s in r.get("slices", []):
        bv = s.get("build_version") or {}
        tools = ", ".join(f"{t['tool']} {t['version']}" for t in bv.get("tools", []))
        out.append(f"- {s['arch']}: UUID {s['uuid']}, minos {bv.get('minos')}, sdk {bv.get('sdk')}, {tools}")
    out += [""] + rust_line(r)
    out += ["## Nested code", ""]
    out += _table(["Path", "Kind", "Architectures"], [[n["path"], n["kind"], " ".join(n.get("archs", []))] for n in r.get("nested_bundles", []) + r.get("macho_files", [])])
    return out + [""]


def rust_line(r: dict) -> List[str]:
    commits = r.get("rustc_commits") or []
    return [f"Built with Rust: compiler commit {', '.join(commits)} (compare with `rustc --version --verbose`).", ""] if commits else []


def build_md(b: dict) -> List[str]:
    rows = [
        ["Source", f"{b['source']} @ {b.get('source_commit')}"],
        ["Recipe", b.get("recipe") or "none (xcodebuild)"],
        ["Scheme", b.get("scheme") or "-"],
        ["Work directory", b["workdir"]],
        ["Result", "ok" if b["exit_code"] == 0 and b.get("app") else b.get("error", "failed")],
        ["Seconds", b["seconds"]],
        ["Xcode", f"{b['toolchain'].get('Xcode')} ({b['toolchain'].get('DTXcodeBuild')})"],
        ["SDK", b["toolchain"].get("DTSDKBuild")],
        ["macOS build", b["toolchain"].get("BuildMachineOSBuild")],
    ]
    if b.get("xcodebuild"):
        commands = [" ".join(_quote(c) for c in b["xcodebuild"])]
    else:
        commands = list(b.get("commands", []))
    out = _table(["", ""], rows) + ["", "```"] + commands + ["```", ""]
    if b.get("notes"):
        out += [f"- {n}" for n in b["notes"]] + [""]
    if b.get("toolchain_checks"):
        out += _table(["Toolchain check", "Expected", "Got", "OK"], [[c["command"], c["expect"], c["got"], "yes" if c["ok"] else "no"] for c in b["toolchain_checks"]]) + [""]
    if b.get("packages"):
        out += ["Swift packages resolved by xcodebuild:", ""]
        out += _table(["Package", "Version", "Revision", "Location"], [[p["identity"], p.get("version"), (p.get("revision") or "")[:12], p.get("location")] for p in b["packages"]])
        out.append("")
        if b.get("packages_pinned") is False:
            out += ["The project commits no Package.resolved, or the recipe lets packages resolve: these are the versions of the day of the build.", ""]
    pinned = b.get("packages_before")
    if pinned:
        out += [f"Packages moved back to {pinned['before']}:", ""]
        if pinned.get("error"):
            out += [pinned["error"], ""]
        rows = [
            [c.get("identity"), c.get("branch") or f"{c.get('from_version')} -> {c.get('to_version')}", f"{(c.get('from') or '')[:12]} ({c.get('from_time')})",
             f"{(c.get('to') or '')[:12]} ({c.get('to_time')})" if c.get("to") else c.get("error")]
            for c in pinned.get("changes", [])
        ]
        out += (_table(["Package", "Branch or version", "Resolved today", "Used instead"], rows) if rows else ["No pin was newer than that date."]) + [""]
    if b.get("log_tail"):
        out += ["```"] + b["log_tail"] + ["```", ""]
    return out


def _quote(s: str) -> str:
    return s if s and all(c.isalnum() or c in "-_=/.,:@+" for c in s) else "'" + s.replace("'", "'\\''") + "'"


def verify_md(r: dict) -> List[str]:
    out = [f"# rebild verify: {r['release']['name']} {r['release'].get('version')}", ""]
    if r.get("warnings"):
        out += ["**Warnings**", ""] + [f"- {w}" for w in r["warnings"]] + [""]
    if r["release"].get("built"):
        out += [f"Release built on {r['release']['built']} (the timestamp in its asset catalog).", ""]
    att = r.get("attestation")
    if att:
        out += ["## Provenance attestation", ""]
        if not att.get("verified"):
            out += [f"Not verified: {att.get('error')}", ""]
        else:
            rows = [
                [a.get("source_repository"), a.get("source_ref"), a.get("source_commit"), a.get("signer_workflow"), ", ".join(x or "" for x in a.get("subjects", []))]
                for a in att["attestations"]
            ]
            out += [f"Verified with `gh attestation verify` ({att.get('bundle')}).", ""]
            out += _table(["Repository", "Ref", "Commit", "Signer workflow", "Subject SHA-256"], rows) + [""]
    out += ["## Rebuild", ""] + build_md(r["build"])
    if r.get("compare"):
        out += ["## Comparison", ""] + compare_md(r["compare"])
    return out


def twice_md(r: dict) -> List[str]:
    out = [f"# rebild twice: {r.get('scheme') or 'recipe'}", "", f"Source: `{r['source']}`", ""]
    rows = []
    for b in r["builds"]:
        rows.append([b["label"], b["workdir"], "ok" if b.get("app") else b.get("error", "failed"), b["seconds"]])
    out += _table(["Build", "Path", "Result", "Seconds"], rows) + [""]
    rows = []
    for name, c in r["pairs"].items():
        if c is None:
            rows.append([name, "not run", "", "", ""])
            continue
        s = c["summary"]
        rows.append([name, c["verdict"], f"{s['different']} of {s['files']}", f"{s['macho_different']} of {s['macho_files']}", ", ".join(x["id"] for x in c["causes"])])
    out += _table(["Pair", "Verdict", "Files different", "Mach-O different", "Causes"], rows) + [""]
    for name, c in r["pairs"].items():
        if c:
            out += [f"## {name}", ""] + compare_md(c)
    return out


_HOME = str(Path.home())
# User names in the build paths that a release embeds. CI accounts and shared folders are not personal.
_OTHER_USER = re.compile(r"/Users/(?!runner/|Shared/|\[user\]/)[^/\s\x22\x27|`\\]+/")
_HOME_PATTERNS: dict = {}


def _home_pattern(home: str):
    """One path under the home folder: components may hold spaces, never these delimiters."""
    if home in ("/", ""):
        return None
    if home not in _HOME_PATTERNS:
        _HOME_PATTERNS[home] = re.compile(re.escape(home) + r"(?:/[^/\n|`\x22\x27()<>\\]+)+")
    return _HOME_PATTERNS[home]


def redact_text(text: str, home: str = _HOME) -> str:
    """Keep private paths out of a report.

    A path under the home folder of whoever runs rebild is cut to its last two components
    (`src/Rectangle`, `rebuild/Rectangle.app`): folder names say where and how someone
    works. The user name inside a build path found in a release becomes `[user]`.
    """
    pattern = _home_pattern(home)
    if pattern is not None:
        text = pattern.sub(lambda m: "/".join(m.group(0)[len(home):].strip("/").split("/")[-2:]), text)
        text = text.replace(home, "~")
    return _OTHER_USER.sub("/Users/[user]/", text)


def redact(obj, home: str = _HOME):
    """Apply redact_text to every string of a report."""
    if isinstance(obj, str):
        return redact_text(obj, home)
    if isinstance(obj, dict):
        return {redact(k, home) if isinstance(k, str) else k: redact(v, home) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [redact(v, home) for v in obj]
    return obj


def write(out_dir: str, name: str, data: dict, lines: List[str]) -> None:
    p = Path(out_dir)
    p.mkdir(parents=True, exist_ok=True)
    (p / f"{name}.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
    (p / f"{name}.md").write_text("\n".join(lines).rstrip() + "\n")

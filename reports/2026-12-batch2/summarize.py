"""Print the result tables of reports/2026-12-batch2/README.md from the JSON reports.

Run: python3 -I reports/2026-12-batch2/summarize.py
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPS = [
    ("pareto", "Pareto Security"),
    ("coteditor", "CotEditor"),
    ("alt-tab", "AltTab"),
    ("secretive", "Secretive"),
    ("lulu", "LuLu"),
    ("monitorcontrol", "MonitorControl"),
    ("macpass", "MacPass"),
    ("cinny", "Cinny"),
]


def load(app: str, name: str):
    p = HERE / app / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def cats(summary: dict) -> str:
    by = dict(summary["by_category"])
    one_side = summary["only_a"] + summary["only_b"]
    if one_side:
        by["structure"] = by.get("structure", 0) + one_side
    return ", ".join(f"{k} {v}" for k, v in sorted(by.items())) or "none"


def macho_counts(c: dict) -> str:
    by = {}
    for f in c["files"]:
        if f["kind"] == "mach-o":
            by[f["category"]] = by.get(f["category"], 0) + 1
    parts = ", ".join(f"{n} {k}" for k, n in sorted(by.items())) or "none differ"
    return f"{parts} (of {c['summary']['macho_files']})"


def compare_cell(c) -> str:
    if c is None:
        return "not built"
    s = c["summary"]
    return f"**{c['verdict']}**: {s['different'] + s['only_a'] + s['only_b']}/{s['files']} files; Mach-O {macho_counts(c)}; {cats(s)}"


def why_not_built(build: dict) -> str:
    text = " ".join(build.get("log_tail") or [])
    m = re.search(r"deployment target '\w+' is set to ([0-9.]+), but the range of supported deployment target versions is ([0-9.]+)", text)
    if m:
        return f"does not build with this Xcode: deployment target {m.group(1)}, minimum {m.group(2)}"
    return "build failed: " + (build.get("error") or "see the log")


def table(header, body) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    return "\n".join(out)


def main() -> int:
    tool_rows, rows, page_rows, recipe_rows = [], [], [], []
    for app, title in APPS:
        i = load(app, "inspect")
        v = load(app, "verify")
        t = load(app, "twice")
        r = load(app, "recipe")
        if i is None:
            continue
        tc = i.get("toolchain", {})
        local = (v or {}).get("local_toolchain", {})
        if tc.get("DTXcodeBuild"):
            tools = f"{tc.get('DTXcodeBuild')} / {tc.get('DTSDKBuild')} / {tc.get('BuildMachineOSBuild')}"
            same = "same Xcode" if local and tc.get("DTXcodeBuild") == local.get("DTXcodeBuild") else "other Xcode" if local else "not built"
        else:
            checks = (v or {}).get("build", {}).get("toolchain_checks", [])
            tools = "not an Xcode build"
            same = "other toolchain" if checks and not all(c["ok"] for c in checks) else "-" if not checks else "recipe checks pass"
            if v and v.get("verifiable_here") is False and same == "recipe checks pass":
                same = "recipe checks pass, other linker and SDK"
        sig = (i.get("signature") or {}).get("authority") or ["not signed"]
        tool_rows.append([f"{title} {i.get('version')} ({i.get('build')})", tools, same, " ".join(i.get("archs", [])), len(i.get("macho_files", [])), sig[0].replace("Developer ID Application: ", "")])

        if v is None:
            rows.append([title, "not built", "", "", ""])
        elif not v.get("compare"):
            rows.append([title, why_not_built(v["build"]), "", "", ""])
        else:
            attempts = v.get("attempts") or []
            first = f"**{attempts[0]['verdict']}**: {attempts[0]['summary']['different']}/{attempts[0]['summary']['files']} files; {cats(attempts[0]['summary'])}" if attempts else compare_cell(v["compare"])
            if attempts:
                final = f"{compare_cell(v['compare'])} (after {len(attempts)} more rebuild{'s' if len(attempts) > 1 else ''})"
            elif v.get("verifiable_here") is False:
                final = "not tried: other toolchain"
            else:
                final = "nothing to line up"

            def pair(key):
                if t is None:
                    return "not run"
                return compare_cell(t["pairs"].get(key)) if t["pairs"].get(key) else "build failed"

            rows.append([title, first, final, pair("same path (run 1 vs run 2)"), pair("other path (run 1 vs run 3)")])
            p = v["compare"]["signed_pages"].get("release") or {}
            g = v["release"].get("gatekeeper", {})
            pages = f"{p['other_pages_matching']} of {p['other_pages']} ({100.0 * p['other_pages_matching'] / p['other_pages']:.1f}%)" if p.get("other_pages") else "release not signed"
            page_rows.append([title, pages, " / ".join(str(x).split(": ")[-1] for x in g.values()) or "-"])
        if r is not None:
            kinds = {}
            for f in r["findings"]:
                kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
            xc = r["recipe"].get("xcodebuild") or {}
            how = ", ".join(f"{k} {json.dumps(val) if not isinstance(val, str) else val}" for k, val in xc.items()) or "; ".join(r["recipe"].get("commands", [])) or "-"
            recipe_rows.append([title, how, ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "nothing found"])

    print(table(["Release", "Xcode / SDK / macOS build of the release", "vs this Mac", "Archs", "Mach-O files", "Signed by"], tool_rows))
    print()
    print(table(["App", "Release vs first rebuild", "Release vs rebuild after `--auto`", "Twice, same path", "Twice, other path"], rows))
    print()
    print(table(["App", "Signed pages of the release that match the final rebuild", "Release: codesign / spctl / stapler"], page_rows))
    print()
    print(table(["App", "Proposed recipe", "What can stand in the way"], recipe_rows))
    print()
    print(table(
        ["Comparison", "Level", "Mach-O files identical", "Bytes that differ in the others", "LC_UUID", "other build records", "path strings", "anything else", "Other files that differ"],
        byte_rows(),
    ))
    return 0


LEVELS = {"identical": "identical, byte for byte", "equivalent": "code matches, not identical", "different": "different"}


def byte_row(name: str, c) -> list:
    s = c["summary"]
    mb = s["macho_bytes"]
    same = s["macho_files"] - s["macho_different"]
    other = ", ".join(f"{v} {k}" for k, v in s["other_files_by_category"].items()) or "none"
    if mb["slices_of_another_size"]:
        return [name, LEVELS[c["verdict"]], f"{same} of {s['macho_files']}", f"not countable: {mb['slices_of_another_size']} slices have another size", "", "", "", "", other]
    return [name, LEVELS[c["verdict"]], f"{same} of {s['macho_files']}", mb["total"], mb["uuid"], mb["build-version"], mb["build-path"], mb["other"], other]


def byte_rows() -> list:
    rows = []
    for folder, name in (("hidden-bar-matched", "Hidden Bar 1.13.4, release vs rebuild (source root 127)"), ("stats-matched", "Stats 3.1.2, release vs rebuild (source root 33)")):
        c = load(f"bytes/{folder}", "compare")
        if c:
            rows.append(byte_row(name, c))
    v = load("bytes/stats-lengths", "verify")
    if v and v.get("compare"):
        rows.append(byte_row("Stats 3.1.2, release vs rebuild (source root 33, DerivedData 89)", v["compare"]))
    for app, title in APPS:
        v = load(app, "verify")
        if v and v.get("compare") and v.get("verifiable_here") is not False:
            rows.append(byte_row(f"{title}, release vs last rebuild", v["compare"]))
        t = load(app, "twice")
        for key, label in (("same path (run 1 vs run 2)", "two builds, same path"), ("other path (run 1 vs run 3)", "two builds, other path")):
            if t and t["pairs"].get(key):
                rows.append(byte_row(f"{title}, {label}", t["pairs"][key]))
    return rows


if __name__ == "__main__":
    sys.exit(main())

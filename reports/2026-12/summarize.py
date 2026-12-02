"""Print the result tables of reports/2026-12/README.md from the JSON reports.

Run: python3 -I reports/2026-12/summarize.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPS = [
    ("rectangle", "Rectangle"),
    ("hidden-bar", "Hidden Bar"),
    ("stats", "Stats"),
    ("thaw", "Thaw"),
    ("maccy", "Maccy"),
]


def load(app: str, name: str):
    p = HERE / app / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def counts(c: dict) -> str:
    s = c["summary"]
    return f"{s['different'] + s['only_a'] + s['only_b']}/{s['files']}"


def macho_counts(c: dict) -> str:
    """Differing Mach-O files by category, out of all Mach-O files."""
    s = c["summary"]
    by = {}
    for f in c["files"]:
        if f["kind"] == "mach-o":
            by[f["category"]] = by.get(f["category"], 0) + 1
    parts = ", ".join(f"{n} {k}" for k, n in sorted(by.items())) or "none differ"
    return f"{parts} (of {s['macho_files']})"


def cats(c: dict) -> str:
    by = dict(c["summary"]["by_category"])
    if c["summary"]["only_a"] or c["summary"]["only_b"]:
        by["structure"] = by.get("structure", 0) + c["summary"]["only_a"] + c["summary"]["only_b"]
    return ", ".join(f"{k} {v}" for k, v in sorted(by.items())) or "none"


def verify_cell(v) -> str:
    if v is None:
        return "not run"
    if not v.get("compare"):
        return "build failed"
    c = v["compare"]
    return f"**{c['verdict']}**: {counts(c)} files; Mach-O {macho_counts(c)}; {cats(c)}"


def twice_cell(t, key: str) -> str:
    if t is None:
        return "not run"
    c = t["pairs"].get(key)
    if c is None:
        return "build failed"
    return f"**{c['verdict']}**: {counts(c)} files; Mach-O {macho_counts(c)}; {cats(c)}"


def main() -> int:
    rows = []
    tool_rows = []
    for app, title in APPS:
        v = load(app, "verify")
        vm = load(app, "verify-matched")
        t = load(app, "twice")
        if v is None:
            continue
        rel = v["release"]
        tc = rel.get("toolchain", {})
        local = v.get("local_toolchain", {})
        same = all(tc.get(k) == local.get(k) for k in ("DTXcodeBuild", "DTSDKBuild", "BuildMachineOSBuild"))
        tool_rows.append(
            [
                f"{title} {rel.get('version')} ({rel.get('build')})",
                f"{tc.get('DTXcodeBuild')} / {tc.get('DTSDKBuild')} / {tc.get('BuildMachineOSBuild')}",
                "same" if same else "different",
                " ".join(rel.get("archs", [])),
                str(len(rel.get("macho_files", []))),
                f"{v['build'].get('seconds')} s",
            ]
        )
        rows.append(
            [
                title,
                verify_cell(v),
                verify_cell(vm) if vm else ("not run: different Xcode" if not same else "not run"),
                twice_cell(t, "same path (run 1 vs run 2)"),
                twice_cell(t, "other path (run 1 vs run 3)"),
            ]
        )

    def table(header, body):
        out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
        out += ["| " + " | ".join(r) + " |" for r in body]
        return "\n".join(out)

    print(table(["Release", "Xcode / SDK / macOS build of the release", "vs this Mac", "Archs", "Mach-O files", "Rebuild time"], tool_rows))
    print()
    print(
        table(
            ["App", "Release vs rebuild", "Release vs rebuild, same path length", "Twice, same path", "Twice, other path"],
            rows,
        )
    )
    print()
    page_rows = []
    for app, title in APPS:
        cells = [title]
        for name in ("verify", "verify-matched"):
            v = load(app, name)
            if v is None or not v.get("compare"):
                cells.append("not run")
                continue
            t = v["compare"]["signed_pages"]["release"]
            pct = 100.0 * t["other_pages_matching"] / t["other_pages"] if t["other_pages"] else 0.0
            cells.append(f"{t['other_pages_matching']} of {t['other_pages']} ({pct:.1f}%)")
        v = load(app, "verify")
        g = v["release"].get("gatekeeper", {}) if v else {}
        cells.append(" / ".join(g.values()))
        page_rows.append(cells)
    print(
        table(
            ["App", "Signed pages that match the rebuild", "Same, same path length", "Release: codesign / spctl / stapler"],
            page_rows,
        )
    )
    print()
    rect = load("rectangle", "verify-matched-scrollbars")
    auto = load("hidden-bar", "verify-auto")
    extra = []
    if rect:
        extra.append(["Rectangle, same path length and scroll bars set to «when scrolling»", verify_cell(rect)])
    if auto:
        first = auto.get("attempts", [{}])[0]
        extra.append([f"Hidden Bar with `verify --auto` (first attempt {first.get('verdict')}, then {len(auto['build']['source_root'])} characters)", verify_cell(auto)])
    print(table(["Extra run", "Release vs rebuild"], extra))
    print()
    change_rows = []
    for app, title in APPS:
        c = load(app, "changes")
        if c is None:
            continue
        fs = c["file_comparison"]["summary"]
        same = [x["component"].rsplit("/", 1)[-1] for x in c["file_comparison"]["components"] if x["verdict"] == "identical" and x["component"] != "(app)"]
        change_rows.append(
            [
                title,
                f"{c['old']['version']} ({c['old']['build']}) to {c['new']['version']} ({c['new']['build']})",
                str(c["notable"]),
                f"{fs['identical']} same, {fs['different']} changed, {fs['only_b']} added, {fs['only_a']} removed",
                ", ".join(same) or "none",
            ]
        )
    print(table(["App", "Versions", "Changes worth reading", "Files, signatures removed", "Bundled components unchanged"], change_rows))
    print()
    recipe_rows = []
    for app, title in APPS:
        r = load(app, "recipe")
        if r is None:
            continue
        kinds = {}
        for f in r["findings"]:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        xc = r["recipe"].get("xcodebuild", {})
        recipe_rows.append(
            [
                title,
                xc.get("scheme", "-") + (f", {xc['configuration']}" if xc.get("configuration") else ""),
                r["recipe"].get("toolchain", [{}])[0].get("expect", "-"),
                ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "nothing found",
            ]
        )
    print(table(["App", "Proposed scheme", "Toolchain the recipe expects", "What can stand in the way"], recipe_rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())

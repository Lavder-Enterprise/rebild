"""Command line interface: inspect, build, compare, twice, verify."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__, attest, build, bundle, changes, compare, explain, profile, recipe, report, watch

EXIT_OK = 0
EXIT_DIFFERENT = 1
EXIT_ERROR = 2


def _emit(args, name: str, data: dict, lines: List[str]) -> None:
    data = report.redact(data)
    lines = [report.redact(line) for line in lines]
    if getattr(args, "out", None):
        report.write(args.out, name, data, lines)
    if args.json:
        print(json.dumps(data, indent=2, default=str))
    else:
        print("\n".join(lines))


def _build_kwargs(args) -> dict:
    recipe = build.load_recipe(args.src, args.recipe)
    if recipe is None and not args.scheme:
        raise SystemExit(f"rebild: pass --scheme, --recipe, or put a {build.RECIPE_NAME} at the source root")
    return {
        "recipe": recipe,
        "scheme": args.scheme,
        "project": args.project,
        "workspace": args.workspace,
        "configuration": args.configuration,
        "settings": args.setting,
        "resolved_only": not args.allow_resolve,
        "sign": args.sign,
        "root_length": args.root_length,
        "packages_before": args.packages_before,
        "derived_length": args.derived_length,
        "keep_workdir": args.keep_workdir,
        "min_free": args.min_free_gb,
    }


def cmd_inspect(args) -> int:
    data = bundle.inspect(args.input)
    prof = profile.profile(args.input, hash_files=not args.no_hash)
    if args.hf:
        checked = {c["path"]: c for c in profile.check_models(prof["ai"]["models"], args.hf) if "path" in c}
        for m in prof["ai"]["models"]:
            m["published_as"] = checked.get(m["path"], {}).get("published_as")
    data["profile"] = {k: v for k, v in prof.items() if k not in ("input", "toolchain", "archs")}
    _emit(args, "inspect", data, report.inspect_md(data) + changes.profile_md(prof))
    return EXIT_OK


def cmd_changes(args) -> int:
    data = changes.changes(args.old, args.new)
    _emit(args, "changes", data, changes.changes_md(data))
    return EXIT_DIFFERENT if args.fail_on_notable and data["notable"] else EXIT_OK


def cmd_build(args) -> int:
    rec = build.build(args.src, out=args.out, archs=args.archs, workdir=args.workdir, **_build_kwargs(args))
    _emit(args, "build", rec, ["# rebild build", ""] + report.build_md(rec))
    return EXIT_OK if rec.get("app") else EXIT_ERROR


def _exit_for(verdict: str) -> int:
    return EXIT_OK if verdict in (compare.IDENTICAL, compare.EQUIVALENT) else EXIT_DIFFERENT


def cmd_compare(args) -> int:
    labels = tuple(args.labels.split(",", 1)) if args.labels else ("a", "b")
    data = compare.compare(args.a, args.b, labels=labels, keep=args.keep)
    _emit(args, "compare", data, report.compare_md(data, title=f"rebild compare: {labels[0]} vs {labels[1]}"))
    return _exit_for(data["verdict"])


def _reuse(path: str) -> dict:
    p = Path(path)
    rec = json.loads((p / "build.json").read_text())
    if not rec.get("app") or not Path(rec["app"]).is_dir():
        raise SystemExit(f"rebild: {p} holds no successful build (builds are deleted after their report unless --keep-builds is given)")
    return rec


def cmd_explain(args) -> int:
    try:
        data = json.loads(Path(args.report).read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"rebild: cannot read {args.report}: {e}")
    if args.language != "English" and not args.llm_command:
        print("rebild: --language needs --llm-command; the built-in text is English", file=sys.stderr)
    out = explain.explain(data, args.llm_command, args.language)
    _emit(args, "explain", out, explain.explain_md(out))
    return EXIT_OK


def cmd_recipe(args) -> int:
    release = bundle.inspect(args.release) if args.release else None
    out = recipe.propose(args.src, release)
    if args.llm_command:
        out["model"] = recipe.ask_model(args.llm_command, out)
    if args.write:
        if not out["recipe"]:
            raise SystemExit("rebild: no recipe to write")
        Path(args.write).write_text(json.dumps(out["recipe"], indent=2) + "\n")
    _emit(args, "recipe", out, recipe.recipe_md(out))
    return EXIT_OK if out["recipe"] else EXIT_ERROR


def cmd_attest(args) -> int:
    try:
        data = json.loads(Path(args.report).read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"rebild: cannot read {args.report}: {e}")
    st = attest.statement(data, args.release, args.source_uri)
    if args.out:
        report.write(args.out, "attestation", st, attest.statement_md(st))
    # The statement is the product of this command, so it is always printed as JSON.
    print(json.dumps(st, indent=2))
    return EXIT_OK


def cmd_watch(args) -> int:
    data = report.redact(watch.watch(args.watchlist, state=args.state, fetch=args.fetch, only=args.only, run=main, workdir=args.workdir))
    if args.json:
        print(json.dumps(data, indent=2, default=str))
    else:
        print("\n".join(watch.watch_md(data)))
    return EXIT_ERROR if any(a.get("status") == "error" for a in data["apps"]) else EXIT_OK


def _build_or_reuse(args, out: Path, workdir: str, kw: dict) -> dict:
    """Build into out, or with --reuse take the successful build already there."""
    if getattr(args, "reuse", False) and (out / "build.json").exists():
        rec = json.loads((out / "build.json").read_text())
        if rec.get("app") and Path(rec["app"]).is_dir():
            return rec
    return build.build(args.src, out=str(out), archs=args.archs, workdir=workdir, **kw)


def cmd_twice(args) -> int:
    out = Path(args.out)
    kw = _build_kwargs(args)
    builds = []
    if args.first:
        first = _reuse(args.first)
        if first.get("workdir") != args.workdir:
            print(f"rebild: warning: --first was built in {first.get('workdir')}, not {args.workdir}", file=sys.stderr)
        first["label"] = "run 1 (reused)"
        builds.append(first)
    else:
        b = _build_or_reuse(args, out / "run1", args.workdir, kw)
        b["label"] = "run 1"
        builds.append(b)
    b = _build_or_reuse(args, out / "run2", args.workdir, kw)
    b["label"] = "run 2, same path"
    builds.append(b)
    alt = args.alt_workdir or build.alternate_workdir(args.workdir)
    b = _build_or_reuse(args, out / "run3", alt, kw)
    b["label"] = "run 3, other path"
    builds.append(b)

    pairs = {}
    a = builds[0].get("app")
    for name, label, other in (
        ("same path (run 1 vs run 2)", "run2", builds[1]),
        ("other path (run 1 vs run 3)", "run3", builds[2]),
    ):
        pairs[name] = compare.compare(a, other["app"], labels=("run1", label)) if a and other.get("app") else None
    data = {"tool": "rebild", "command": "twice", "source": str(Path(args.src).resolve()), "scheme": args.scheme, "builds": builds, "pairs": pairs}
    _emit(args, "twice", data, report.twice_md(data))
    if not args.keep_builds:
        # The comparison is written: the copies this command built are not needed any more.
        for b in builds[0 if not args.first else 1:]:
            build.discard_app(b)
    if any(p is None for p in pairs.values()):
        return EXIT_ERROR
    return max(_exit_for(p["verdict"]) for p in pairs.values())


def _reusable(path: Path, args) -> Optional[dict]:
    """With --reuse: the build already in path, when it was made with the lengths and package date now asked for."""
    try:
        rec = json.loads((path / "build.json").read_text())
    except (OSError, ValueError):
        return None
    before = (rec.get("packages_before") or {}).get("before")
    ok = (
        rec.get("app")
        and Path(rec["app"]).is_dir()
        and rec.get("workdir") == args.workdir
        and (not args.root_length or len(rec.get("source_root") or "") == args.root_length)
        and (not args.derived_length or len(rec.get("derived_root") or "") == args.derived_length)
        and (not args.packages_before or before == build.iso_time(build.parse_time(args.packages_before)))
    )
    return rec if ok else None


def _path_plan(cmp: dict, release: dict, rec: dict, workdir: str) -> Optional[dict]:
    """Build path lengths that would line the rebuild up with the release: {"root_length", "derived_length", "workdir", "why"}.

    One length difference: the source root. Several: the app's own sources, local Swift packages
    (same folder, but under /private/tmp the compiler sees them with the longer spelling of the
    path) and the packages checked out in DerivedData. Each group of operands that differ by the
    same amount is one folder.
    """
    have = len(rec.get("source_root") or "")
    cause = next((c for c in cmp["causes"] if c["id"] == "path-length"), None)
    if not have or cause is None:
        root = release_source_root(release)
        if have and root and len(root) != have:
            return {"root_length": len(root), "why": f"the release was built from a source root of {len(root)} characters, this rebuild's has {have}"}
        return None
    deltas = {int(k): v for k, v in (cause["evidence"].get("deltas") or {str(cause["evidence"]["delta"]): 1}).items()}
    if len(deltas) == 1:
        want = have + next(iter(deltas))
        return {"root_length": want, "why": f"the release was built from a source root of {want} characters, this rebuild's has {have}"}
    mapped = build.compiler_path(workdir) != workdir
    extra = len(workdir) - len(build.compiler_path(workdir))  # 8 under /private/tmp
    main = max(deltas, key=lambda d: deltas[d])
    plan: dict = {}
    if mapped and any(d - extra in deltas for d in deltas):
        # The same folder seen with two spellings: move to a path without a symbolic link.
        main = max(d for d in deltas if d - extra in deltas)
        plan["workdir"] = build.REAL_WORKDIR
        rest = [d for d in deltas if d not in (main, main - extra)]
    else:
        rest = [d for d in deltas if d != main]
    plan["root_length"] = have + main
    why = f"the release was built from a source root of {have + main} characters, this rebuild's has {have}"
    derived_root = rec.get("derived_root") or (rec.get("workdir") or workdir).rstrip("/") + "/DerivedData/"
    if len(rest) == 1:
        plan["derived_length"] = len(derived_root) + rest[0]
        why += f", and with a DerivedData folder of {plan['derived_length']} characters, this rebuild's has {len(derived_root)}"
    if plan.get("workdir"):
        why += f"; building in {plan['workdir']}, where every folder has one spelling"
    plan["why"] = why
    return plan


def _next_step(cmp: dict, release: dict, rec: dict, tried: set, workdir: str = build.DEFAULT_WORKDIR):
    """What `verify --auto` can still line up with the release: (kind, value, why), or None.

    First the dependencies: a build that resolved its Swift packages today, because the
    project commits no Package.resolved, may have newer ones than the release. Then the
    length of the source path.
    """
    if "packages" not in tried and rec.get("packages") and rec.get("packages_pinned") is False and release.get("built"):
        return ("packages", release["built"], f"the project pins no package versions and the release was built on {release['built']}; packages moved back to that date")
    if "root-length" not in tried:
        plan = _path_plan(cmp, release, rec, workdir)
        if plan:
            return ("root-length", plan, plan["why"])
    return None


def release_source_root(release: dict) -> Optional[str]:
    """The directory the release was built from, when its binaries embed source paths."""
    paths = release.get("all_build_paths") or []
    if not paths:
        return None
    parts = [p.split("/") for p in paths]
    common = parts[0][:-1]
    for x in parts[1:]:
        i = 0
        while i < len(common) and i < len(x) - 1 and common[i] == x[i]:
            i += 1
        common = common[:i]
    return "/".join(common) + "/" if len(common) > 1 else None


def cmd_verify(args) -> int:
    out = Path(args.out)
    release = bundle.inspect(args.release)
    local = build.local_toolchain()
    warnings = build.toolchain_mismatch(release.get("toolchain", {}), local)
    archs = args.archs
    if archs == "auto":
        archs = " ".join(release.get("archs", [])) or None
    if args.match_path and not args.root_length:
        root = release_source_root(release)
        if root:
            args.root_length = len(root)
            warnings.append(f"release source root {root} ({len(root)} characters); building with the same length")
        else:
            warnings.append("--match-path: the release embeds no build path; building in the default path")
    if args.build:
        rec = _reuse(args.build)
    else:
        args.archs = archs
        rec = _build_or_reuse(args, out / "rebuild", args.workdir, _build_kwargs(args))
    att = None
    if args.attestation:
        att = bundle.attestation(args.release, args.attestation)
        if not att.get("verified"):
            warnings.append(f"attestation: not verified ({att.get('error')})")
        else:
            commits = {a.get("source_commit") for a in att["attestations"]}
            if rec.get("source_commit") and rec["source_commit"] not in commits:
                warnings.append(f"attestation: the release was built from {', '.join(sorted(c for c in commits if c))}, the source is at {rec['source_commit']}")
    for c in rec.get("toolchain_checks", []):
        if not c["ok"]:
            warnings.append(f"toolchain: `{c['command']}` gave {c['got']!r}, the recipe expects {c['expect']!r}")
    data = {
        "tool": "rebild",
        "command": "verify",
        "release": release,
        "local_toolchain": local,
        "warnings": warnings,
        "attestation": att,
        "build": rec,
        "compare": None,
    }
    if rec.get("app"):
        data["compare"] = compare.compare(args.release, rec["app"], labels=("release", "rebuild"))
        data["verdict"] = data["compare"]["verdict"]
        attempts: List[dict] = []
        tried: set = set()
        want_xcode, have_xcode = release.get("toolchain", {}).get("DTXcodeBuild"), local.get("DTXcodeBuild")
        # With another Xcode the code comes out different whatever else is lined up.
        data["verifiable_here"] = not (want_xcode and have_xcode and want_xcode != have_xcode) and all(c["ok"] for c in rec.get("toolchain_checks", []))
        linked = {k: v for c in data["compare"]["causes"] if c["id"] == "toolchain" for k, v in c["evidence"].items() if k.startswith("linked ")}
        if linked:
            # Same compiler in the recipe, but another Apple linker and SDK underneath it.
            warnings.append("linker and SDK: " + "; ".join(f"{k.split()[-1]}: release {v[0]}, rebuild {v[1]}" for k, v in sorted(linked.items())))
            data["verifiable_here"] = False
        while data["verdict"] == compare.DIFFERENT:
            step = _next_step(data["compare"], release, rec, tried, args.workdir)
            if step is None:
                break
            if not data["verifiable_here"]:
                warnings.append("not verifiable on this machine: the release was built with another toolchain, so a different result says nothing about the source; no further attempts")
                break
            kind, value, why = step
            tried.add(kind)
            if not args.auto or args.build:
                option = f"--packages-before {value}" if kind == "packages" else " ".join(
                    f"--{k.replace('_', '-')} {v}" for k, v in value.items() if k != "why")
                data["suggestion"] = f"{why}: rebuild with {option}, or use --auto"
                warnings.append(data["suggestion"])
                break
            # Next attempt: same source, one more thing lined up with the release.
            previous = {"source_root": rec.get("source_root"), "verdict": data["verdict"], "summary": data["compare"]["summary"], "then": why}
            if kind == "packages":
                args.packages_before = value
            else:
                args.root_length = value["root_length"]
                args.derived_length = value.get("derived_length") or args.derived_length
                args.workdir = value.get("workdir") or args.workdir
            name = "rebuild-matched" if not attempts else f"rebuild-matched-{len(attempts) + 1}"
            rec2 = _reusable(out / name, args) if getattr(args, "reuse", False) else None
            if rec2 is None:
                rec2 = build.build(args.src, out=str(out / name), archs=archs, workdir=args.workdir, **_build_kwargs(args))
            if not rec2.get("app"):
                warnings.append(f"--auto: the rebuild after «{why}» failed, keeping the previous one")
                break
            attempts.append(previous)
            data["build"] = rec = rec2
            data["compare"] = compare.compare(args.release, rec["app"], labels=("release", "rebuild"))
            data["verdict"] = data["compare"]["verdict"]
            warnings.append(f"--auto: the previous rebuild was {previous['verdict']}; {why}, then rebuilt")
        if attempts:
            data["attempts"] = attempts
        if not args.keep_builds and not args.build:
            # Keep one rebuilt copy, the one the verdict is about.
            for name in ["rebuild", "rebuild-matched"] + [f"rebuild-matched-{i}" for i in range(2, len(attempts) + 2)]:
                try:
                    old = json.loads((out / name / "build.json").read_text())
                except (OSError, ValueError):
                    continue
                if old.get("app") != rec.get("app"):
                    build.discard_app(old)
    else:
        data["verdict"] = "build-failed"
    _emit(args, "verify", data, report.verify_md(data))
    if data["compare"] is None:
        return EXIT_ERROR
    return _exit_for(data["verdict"])


def _add_build_args(p: argparse.ArgumentParser, archs_default: Optional[str] = None) -> None:
    p.add_argument("src", help="source checkout (it is copied, never modified)")
    p.add_argument("--scheme", help="Xcode scheme (not needed with a recipe)")
    p.add_argument(
        "--recipe",
        help=f"build recipe (JSON); default: {build.RECIPE_NAME} at the source root if present. "
        "It runs commands from the source: read it first",
    )
    p.add_argument("--project", help="the .xcodeproj, relative to src (default: the only one)")
    p.add_argument("--workspace", help="a .xcworkspace, relative to src, instead of --project")
    p.add_argument("--configuration", help="default: the scheme's archive configuration")
    p.add_argument("--archs", default=archs_default, help='for example "x86_64 arm64"')
    p.add_argument("--workdir", default=build.DEFAULT_WORKDIR, help="fixed build path (default %(default)s)")
    p.add_argument("--setting", action="append", default=[], metavar="KEY=VALUE", help="extra xcodebuild build setting")
    p.add_argument(
        "--sign",
        choices=("adhoc", "none"),
        default="adhoc",
        help="adhoc (default): Xcode signs with the ad-hoc identity, as a signing release pipeline does; "
        "none: CODE_SIGNING_ALLOWED=NO, the linker then adds its own signature and arm64 code moves",
    )
    p.add_argument(
        "--root-length",
        type=int,
        help="name the source copy so the source root path has this many characters "
        "(match the release's build path length)",
    )
    p.add_argument("--keep-workdir", action="store_true", help="do not delete the work directory after the build (it is several gigabytes)")
    p.add_argument("--min-free-gb", type=float, help="free disk space a build needs to start (default 20, or REBILD_MIN_FREE_GB)")
    p.add_argument(
        "--derived-length",
        type=int,
        help="name the DerivedData folder so its path has this many characters (Swift packages are checked out "
        "inside it, and the length of their paths is compiled into the code)",
    )
    p.add_argument(
        "--packages-before",
        metavar="DATE",
        help="resolve the Swift packages, then move every pin newer than this date (2026-11-29 or "
        "2026-11-29T15:00:22Z) back to what it was then; for projects that commit no Package.resolved",
    )
    p.add_argument(
        "--allow-resolve",
        action="store_true",
        help="let xcodebuild update Swift packages instead of using Package.resolved only",
    )


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="rebild", description="Check whether a macOS app matches its source code.")
    ap.add_argument("--version", action="version", version=f"rebild {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
        p.add_argument("--out", help="also write <name>.json and <name>.md to this directory")

    p = sub.add_parser("inspect", help="version, toolchain, architectures, signature and nested code of an app")
    p.add_argument("input", help=".app, .zip or .dmg")
    p.add_argument("--hf", action="append", default=[], metavar="OWNER/REPO",
                   help="say which bundled model files are byte for byte a file published in this Hugging Face repository")
    p.add_argument("--no-hash", action="store_true", help="do not hash files (faster on apps with large models)")
    common(p)
    p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("changes", help="what changed between two versions of an app as distributed (no source needed)")
    p.add_argument("old", help="the older .app, .zip or .dmg")
    p.add_argument("new", help="the newer one")
    p.add_argument("--fail-on-notable", action="store_true", help="exit with 1 when something worth reading changed")
    common(p)
    p.set_defaults(func=cmd_changes)

    p = sub.add_parser("explain", help="say what a report means in plain words")
    p.add_argument("report", help="a JSON report written by verify, compare, twice, changes or inspect")
    p.add_argument("--llm-command", help="also pipe the text to this command (a local or remote language model) and add its rewrite, clearly labelled")
    p.add_argument("--language", default="English", help="language for the model's rewrite")
    common(p)
    p.set_defaults(func=cmd_explain)

    p = sub.add_parser("recipe", help="propose a build recipe from the project's schemes, CI files and scripts; builds nothing")
    p.add_argument("src", help="source checkout")
    p.add_argument("--release", help="the published .app, .zip or .dmg: its toolchain goes into the recipe")
    p.add_argument("--llm-command", help="also ask this command (a language model) for a second proposal; it is validated, never run")
    p.add_argument("--write", metavar="FILE", help="write the proposed recipe to FILE")
    common(p)
    p.set_defaults(func=cmd_recipe)

    p = sub.add_parser("build", help="archive the app from source, unsigned, in a fixed path")
    _add_build_args(p)
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", required=True, help="where to put the app, build.json and the xcodebuild log")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("compare", help="compare two apps after removing signatures and tickets")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--labels", help="names for the two sides, for example release,rebuild")
    p.add_argument("--keep", help="keep the normalized copies in this directory")
    common(p)
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("twice", help="build three times (same path twice, then another path) and compare")
    _add_build_args(p)
    p.add_argument("--alt-workdir", help="the other path (default: a longer path next to --workdir)")
    p.add_argument("--first", help="reuse this build directory (with build.json) as run 1")
    p.add_argument("--reuse", action="store_true", help="reuse successful builds already in --out")
    p.add_argument("--keep-builds", action="store_true", help="keep the app copies this command builds (default: delete them once the report is written)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_twice)

    p = sub.add_parser("verify", help="inspect a release, rebuild it from source and compare")
    p.add_argument("release", help=".app, .zip or .dmg as distributed")
    _add_build_args(p, archs_default="auto")
    p.add_argument("--build", help="reuse this build directory (with build.json) instead of building")
    p.add_argument("--reuse", action="store_true", help="reuse a successful build already in --out/rebuild")
    p.add_argument("--keep-builds", action="store_true", help="keep the app copies of earlier attempts (default: only the last rebuild is kept)")
    p.add_argument(
        "--auto",
        action="store_true",
        help="when the only obstacle is the length of the build path, rebuild once more with the release's length",
    )
    p.add_argument(
        "--attestation",
        metavar="OWNER/REPO",
        help="also verify the release file's GitHub build provenance attestation (gh attestation verify) "
        "and compare its source commit with the source",
    )
    p.add_argument(
        "--match-path",
        action="store_true",
        help="read the source root from the paths embedded in the release and build with a root of the same length",
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("attest", help="write an unsigned in-toto statement about a release file from a verify report")
    p.add_argument("report", help="verify.json, as written by `rebild verify --out`")
    p.add_argument("--release", help="the release file itself: its SHA-256 is computed and must match the report's")
    p.add_argument("--source-uri", help="where the source is, for example git+https://github.com/OWNER/REPO@TAG")
    p.add_argument("--out", help="also write attestation.json and attestation.md to this directory")
    p.set_defaults(func=cmd_attest)

    p = sub.add_parser("watch", help="look up the latest release of each app in a watchlist; with --fetch, download, compare and rebuild the new ones")
    p.add_argument("watchlist", help="JSON file: {\"apps\": [{\"name\", \"repo\", \"asset\", \"scheme\" or \"recipe\"}]}")
    p.add_argument("--fetch", action="store_true", help="download new releases and their source, run changes and verify --auto (default: only look)")
    p.add_argument("--state", help="where to keep downloads, reports, state.json and the status page (default: watch-state next to the watchlist)")
    p.add_argument("--only", metavar="NAME", help="only this app of the watchlist")
    p.add_argument("--workdir", help="build path for the rebuilds (default: the one of verify)")
    p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    p.set_defaults(func=cmd_watch)

    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return EXIT_ERROR

"""Rebuild an app from source with xcodebuild archive, unsigned, in a fixed path."""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import List, Optional, Tuple

from . import bundle

DEFAULT_WORKDIR = "/private/tmp/rebild"
MARKER = ".rebild-workdir"

# Sign ad hoc exactly where the project signs. Targets whose identity is empty
# ("Don't Code Sign") stay unsigned: Xcode then lets the linker sign them, which
# changes the arm64 layout, and the release went through the same path. Every
# other identity (Developer ID, Apple Development, "-") becomes the ad-hoc "-".
# $(inherited) here is the target's own value; :identifier turns "" into "" and
# "Developer ID Application" into "Developer_ID_Application", so
# REBILD_HAS_<that> is NO only for the empty identity and YES (the default) otherwise.
ADHOC_SETTINGS = [
    "CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))",
    "REBILD_HAS_=NO",
    "REBILD_ID_NO=",
    "REBILD_ID_YES=-",
    "CODE_SIGN_STYLE=Manual",
    "PROVISIONING_PROFILE_SPECIFIER=",
    "PROVISIONING_PROFILE=",
]


# Failures that say more about building without a person or a certificate than about the
# project. When the log shows one, the build runs once more with the extra arguments.
RETRIES = [
    (
        "requires a provisioning profile",
        ["CODE_SIGN_ENTITLEMENTS="],
        "the entitlements need a provisioning profile, which only the developer has: built without the entitlements file "
        "(entitlements are stored in the signature, which is removed before comparing)",
    ),
    (
        "Validate plug-in",
        ["-skipPackagePluginValidation", "-skipMacroValidation"],
        "the project uses package plug-ins or macros: they ran without Xcode's trust prompt",
    ),
    (
        "must be enabled before it can be used",
        ["-skipPackagePluginValidation", "-skipMacroValidation"],
        "the project uses package plug-ins or macros: they ran without Xcode's trust prompt",
    ),
]


def local_toolchain() -> dict:
    """The toolchain of this machine, with the same names as the Info.plist keys."""
    out: dict = {}
    r = bundle.run(["xcodebuild", "-version"])
    for line in r.stdout.splitlines():
        if line.startswith("Xcode "):
            out["Xcode"] = line.split(" ", 1)[1].strip()
        elif line.startswith("Build version "):
            out["DTXcodeBuild"] = line.rsplit(" ", 1)[1].strip()
    r = bundle.run(["xcrun", "--sdk", "macosx", "--show-sdk-build-version"])
    if r.returncode == 0:
        out["DTSDKBuild"] = r.stdout.strip()
    r = bundle.run(["xcrun", "--sdk", "macosx", "--show-sdk-version"])
    if r.returncode == 0:
        out["SDKVersion"] = r.stdout.strip()
    r = bundle.run(["sw_vers", "-buildVersion"])
    if r.returncode == 0:
        out["BuildMachineOSBuild"] = r.stdout.strip()
    r = bundle.run(["sw_vers", "-productVersion"])
    if r.returncode == 0:
        out["macOS"] = r.stdout.strip()
    out["machine"] = platform.machine()
    return out


def toolchain_mismatch(release_toolchain: dict, local: dict) -> List[str]:
    """Human readable warnings when the release was built with another toolchain."""
    warnings = []
    for key in ("DTXcodeBuild", "DTSDKBuild", "BuildMachineOSBuild"):
        want, have = release_toolchain.get(key), local.get(key)
        if want and have and want != have:
            warnings.append(f"{key}: release {want}, this machine {have}")
    return warnings


DEFAULT_MIN_FREE_GB = 20.0


def min_free_gb() -> float:
    """Free space a build needs before it starts: REBILD_MIN_FREE_GB, or 20 GB."""
    try:
        return float(os.environ.get("REBILD_MIN_FREE_GB", DEFAULT_MIN_FREE_GB))
    except ValueError:
        return DEFAULT_MIN_FREE_GB


def check_free_space(path: Path, need_gb: Optional[float] = None) -> float:
    """Refuse to start a build on a nearly full disk; return the free space in GB.

    A build writes several gigabytes (DerivedData, a Rust target folder, node_modules), and
    a full disk stops every other program on the Mac, not only the build.
    """
    need = min_free_gb() if need_gb is None else need_gb
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    free = shutil.disk_usage(probe).free / 1e9
    if free < need:
        raise SystemExit(
            f"rebild: only {free:.1f} GB free on the disk of {path}; a build needs {need:g} GB to start "
            "(--min-free-gb or REBILD_MIN_FREE_GB changes the limit). Nothing was built."
        )
    return free


def discard_workdir(work: Path) -> None:
    """Delete a work directory that rebild created, and the empty folders it sits in."""
    if (work / MARKER).exists():
        shutil.rmtree(work, ignore_errors=True)
        try:
            os.removedirs(work.parent)  # only empty ones; stops at the first folder with anything in it
        except OSError:
            pass


def discard_app(record: dict) -> None:
    """Delete the app copy of a build whose report is written; build.json and the log stay."""
    app = record.get("app")
    if app and Path(app).suffix == ".app" and (Path(app).parent / "build.json").is_file():
        shutil.rmtree(app, ignore_errors=True)


def _safe_reset(path: Path) -> None:
    """Delete a previous work directory, but only one that rebild created."""
    if path.exists():
        if not (path / MARKER).exists():
            raise SystemExit(f"rebild: {path} exists and was not created by rebild; refusing to delete it")
        shutil.rmtree(path)
    path.mkdir(parents=True)
    (path / MARKER).write_text("created by rebild; deleted and recreated on every build\n")


def find_project(src: Path) -> Optional[Path]:
    projects = sorted(src.glob("*.xcodeproj"))
    return projects[0] if len(projects) == 1 else None


def git_head(src: Path) -> Optional[str]:
    r = bundle.run(["git", "-C", str(src), "rev-parse", "HEAD"])
    return r.stdout.strip() if r.returncode == 0 else None


def resolved_packages(packages_dir: Path) -> List[dict]:
    """Swift packages that xcodebuild resolved, from the workspace state."""
    state = packages_dir / "workspace-state.json"
    try:
        data = json.loads(state.read_text())
    except (OSError, ValueError):
        return []
    out = []
    for dep in data.get("object", {}).get("dependencies", []):
        ref = dep.get("packageRef", {})
        st = dep.get("state", {})
        ver = st.get("checkoutState", {}).get("version") or st.get("version")
        rev = st.get("checkoutState", {}).get("revision")
        out.append({"identity": ref.get("identity"), "location": ref.get("location"), "version": ver, "revision": rev})
    return sorted(out, key=lambda d: d["identity"] or "")


def parse_time(text) -> int:
    """Seconds since the epoch from a number or an ISO 8601 date or date and time (UTC when no zone is given)."""
    from datetime import datetime, timezone

    if isinstance(text, (int, float)) or str(text).isdigit():
        return int(text)
    s = str(text).strip().replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        raise SystemExit(f"rebild: cannot read the date {text!r}; use 2026-11-29 or 2026-11-29T15:00:22Z")
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return int(d.timestamp())


def iso_time(seconds: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def _git(repo: Path, *args: str) -> str:
    r = bundle.run(["git", "-C", str(repo)] + list(args))
    return r.stdout.strip() if r.returncode == 0 else ""


def _semver(tag: str) -> Optional[Tuple[int, ...]]:
    m = re.match(r"^v?(\d+)\.(\d+)(?:\.(\d+))?$", tag)
    return tuple(int(x or 0) for x in m.groups()) if m else None


def pins_before(pins: List[dict], checkouts: Path, before: int) -> List[dict]:
    """Move the pins of a Package.resolved back to what they were at a given time.

    A project that commits no Package.resolved, or follows a branch, builds today with
    newer dependencies than its release did. For each pin whose commit is newer than
    `before`: a branch pin goes to the last commit of that branch before the date; a
    version pin goes to the highest version tag with the same major number whose commit
    is before the date (an approximation: the project's own version rule is not read).
    pins is changed in place; the list of changes is returned.
    """
    changes = []
    by_name = {p.name.lower(): p for p in checkouts.iterdir() if p.is_dir()} if checkouts.is_dir() else {}
    for pin in pins:
        state = pin.get("state") or {}
        rev = state.get("revision")
        name = (pin.get("location") or "").rstrip("/").split("/")[-1]
        name = name[:-4] if name.endswith(".git") else name
        repo = by_name.get(name.lower()) or by_name.get((pin.get("identity") or "").lower())
        if not rev or repo is None:
            continue
        when = _git(repo, "log", "-1", "--format=%ct", rev)
        if not when or int(when) <= before:
            continue
        change = {"identity": pin.get("identity"), "from": rev, "from_time": iso_time(int(when))}
        if state.get("branch"):
            new = _git(repo, "rev-list", "-1", "--first-parent", f"--before={before}", rev)
            change.update({"kind": "branch", "branch": state["branch"]})
        else:
            major = (_semver(state.get("version") or "") or (None,))[0]
            best = None
            for tag in _git(repo, "tag", "--list").splitlines():
                v = _semver(tag)
                if v is None or v[0] != major:
                    continue
                t = _git(repo, "log", "-1", "--format=%ct", tag)
                if t and int(t) <= before and (best is None or v > best[0]):
                    best = (v, tag)
            new = _git(repo, "rev-list", "-1", best[1]) if best else ""
            change.update({"kind": "version", "from_version": state.get("version")})
            if new:
                state["version"] = ".".join(str(x) for x in best[0])
                change["to_version"] = state["version"]
        if not new:
            change["error"] = "no earlier commit or tag found; left as resolved"
            changes.append(change)
            continue
        state["revision"] = new
        change.update({"to": new, "to_time": iso_time(int(_git(repo, "log", "-1", "--format=%ct", new) or 0))})
        changes.append(change)
    return changes


RECIPE_NAME = "rebild.json"
RECIPE_KEYS = {"commands", "app", "env", "toolchain", "xcodebuild", "notes"}
XCODEBUILD_KEYS = {"scheme", "project", "workspace", "configuration", "settings", "action", "args", "resolve_packages", "packages_before"}


def load_recipe(src: str, path: Optional[str]) -> Optional[dict]:
    """The build recipe: the file given with --recipe, else rebild.json at the source root.

    A recipe either lists shell commands that leave an .app behind (any build system:
    Electron, Tauri, PyInstaller, Qt, make...), or gives xcodebuild arguments:

      {"commands": ["npm ci", "npm run make"], "app": "out/*/MyApp.app",
       "env": {"SOURCE_DATE_EPOCH": "1764547200"},
       "toolchain": [{"command": "node --version", "expect": "v22.11.0"}]}

      {"xcodebuild": {"scheme": "MyApp", "project": "MyApp.xcodeproj", "settings": ["K=V"]}}

    More xcodebuild keys, for projects that do not release with a plain archive:
    "action": "build" (the release is the product of `xcodebuild build`, taken from
    Build/Products), "args" (extra xcodebuild options, relative paths are relative to
    the source copy), "resolve_packages": true (no Package.resolved is committed),
    "packages_before": "2026-11-29T15:00:22Z" (resolve the packages, then move every pin
    that is newer than this date back to what it was then; see pins_before).
    """
    if path:
        p = Path(path).expanduser()
    else:
        p = Path(src).expanduser() / RECIPE_NAME
        if not p.is_file():
            return None
    try:
        recipe = json.loads(p.read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"rebild: cannot read recipe {p}: {e}")
    if not isinstance(recipe, dict) or not (recipe.get("commands") or recipe.get("xcodebuild")):
        raise SystemExit(f"rebild: recipe {p} needs \"commands\" (with \"app\") or \"xcodebuild\"")
    unknown = set(recipe) - RECIPE_KEYS
    if unknown:
        raise SystemExit(f"rebild: recipe {p} has unknown keys: {', '.join(sorted(unknown))}")
    if recipe.get("commands") and not recipe.get("app"):
        raise SystemExit(f"rebild: recipe {p} lists commands but not the \"app\" they produce")
    xc = recipe.get("xcodebuild") or {}
    unknown = set(xc) - XCODEBUILD_KEYS
    if unknown:
        raise SystemExit(f"rebild: recipe {p} has unknown xcodebuild keys: {', '.join(sorted(unknown))}")
    if xc.get("action", "archive") not in ("archive", "build"):
        raise SystemExit(f"rebild: recipe {p}: xcodebuild.action must be \"archive\" or \"build\"")
    recipe["_path"] = str(p.resolve())
    return recipe


def check_toolchain(checks: List[dict], cwd: str, env: Optional[dict] = None) -> List[dict]:
    """Run each {"command", "expect"} of a recipe, in the recipe's environment, and say whether the output contains the expected text."""
    out = []
    for c in checks or []:
        r = subprocess.run(["/bin/sh", "-c", c["command"]], cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        text = r.stdout.strip()
        out.append({"command": c["command"], "expect": c.get("expect", ""), "got": text[:200], "ok": c.get("expect", "") in text})
    return out


def build(
    src: str,
    scheme: Optional[str],
    out: str,
    project: Optional[str] = None,
    workspace: Optional[str] = None,
    configuration: Optional[str] = None,
    archs: Optional[str] = None,
    workdir: str = DEFAULT_WORKDIR,
    settings: Optional[List[str]] = None,
    resolved_only: bool = True,
    sign: str = "adhoc",
    root_length: Optional[int] = None,
    recipe: Optional[dict] = None,
    packages_before=None,
    derived_length: Optional[int] = None,
    keep_workdir: bool = False,
    min_free: Optional[float] = None,
) -> dict:
    """Copy src to <workdir>/src, archive it, copy the app to <out>.

    The work directory is wiped first, so every build is a clean build in the same path.
    sign="adhoc" lets Xcode sign with the ad-hoc identity where the project signs
    (see ADHOC_SETTINGS); sign="none" sets CODE_SIGNING_ALLOWED=NO, which makes the
    linker add its own signature and moves arm64 code by 16 bytes
    (see reports/2026-12/README.md).
    root_length names the source directory so that the source root, as the compiler
    sees it, has that many characters (to match the release's build path length).
    """
    src_path = Path(src).expanduser().resolve()
    work = Path(workdir)
    out_path = Path(out).expanduser().resolve()
    check_free_space(work, min_free)
    _safe_reset(work)
    uses_commands = bool(recipe and recipe.get("commands"))
    # Xcode shows /private/tmp as /tmp to the compiler; shell commands see the path as given.
    copy = work / source_dirname(str(work), root_length, mapped=not uses_commands)
    r = bundle.run(["ditto", str(src_path), str(copy)])
    if r.returncode:
        raise SystemExit(f"rebild: cannot copy {src_path}: {r.stderr.strip()}")
    if recipe and recipe.get("commands"):
        record = _build_commands(src_path, work, copy, out_path, recipe)
        if not keep_workdir:
            discard_workdir(work)
        return record
    xc = dict((recipe or {}).get("xcodebuild") or {})
    scheme = scheme or xc.get("scheme")
    project = project or xc.get("project")
    workspace = workspace or xc.get("workspace")
    configuration = configuration or xc.get("configuration")
    settings = list(xc.get("settings") or []) + list(settings or [])
    if not scheme:
        raise SystemExit("rebild: pass --scheme, or a recipe with commands or xcodebuild.scheme")
    # Swift packages are checked out inside DerivedData, and the length of their path is
    # compiled into the code like the source root's: derived_length sets it.
    derived = work / derived_dirname(str(work), derived_length)
    archive = work / "archive" / f"{scheme}.xcarchive"

    action = xc.get("action") or "archive"
    extra_args = [str(a) for a in xc.get("args") or []]
    cmd = ["xcodebuild", action]
    if workspace:
        container = copy / workspace
        target = ["-workspace", str(container)]
        resolved_file = container / "xcshareddata" / "swiftpm" / "Package.resolved"
    else:
        container = copy / project if project else find_project(copy)
        if container is None:
            raise SystemExit("rebild: several or no .xcodeproj found; pass --project")
        target = ["-project", str(container)]
        resolved_file = container / "project.xcworkspace" / "xcshareddata" / "swiftpm" / "Package.resolved"
    target += ["-scheme", scheme]
    cmd += target
    if configuration:
        cmd += ["-configuration", configuration]
    cmd += ["-destination", "generic/platform=macOS"]
    if action == "archive":
        cmd += ["-archivePath", str(archive)]
    cmd += ["-derivedDataPath", str(derived)]
    packages_before = packages_before or xc.get("packages_before")
    resolved_only = bool(packages_before) or (resolved_only and not xc.get("resolve_packages"))
    if resolved_only:
        cmd += ["-onlyUsePackageVersionsFromResolvedFile"]
    cmd += extra_args
    packages_dir = derived / "SourcePackages"
    if "-clonedSourcePackagesDirPath" in extra_args[:-1]:
        packages_dir = copy / extra_args[extra_args.index("-clonedSourcePackagesDirPath") + 1]
    # Only signing changes; every other setting stays as the project defines it.
    if sign == "adhoc":
        cmd += ADHOC_SETTINGS
    elif sign == "none":
        cmd += ["CODE_SIGNING_ALLOWED=NO", "CODE_SIGNING_REQUIRED=NO"]
    else:
        raise SystemExit(f"rebild: unknown signing mode {sign!r}")
    if archs:
        cmd += [f"ARCHS={archs}", "ONLY_ACTIVE_ARCH=NO"]
    cmd += list(settings or [])

    out_path.mkdir(parents=True, exist_ok=True)
    log_path = out_path / "xcodebuild.log"
    start = time.time()
    env = dict(os.environ)
    env.update({k: str(v) for k, v in ((recipe or {}).get("env") or {}).items()})
    checks = check_toolchain((recipe or {}).get("toolchain") or [], str(copy), env)
    pinned = None
    if packages_before:
        # Resolve first, then move the pins that are newer than the date back in time.
        before = parse_time(packages_before)
        pinned = {"before": iso_time(before), "changes": []}
        with open(out_path / "resolve.log", "w") as log:
            code = subprocess.run(["xcodebuild", "-resolvePackageDependencies"] + target + ["-derivedDataPath", str(derived)] + extra_args,
                                  cwd=str(copy), env=env, stdout=log, stderr=subprocess.STDOUT).returncode
        try:
            resolved = json.loads(resolved_file.read_text())
            pinned["changes"] = pins_before(resolved.get("pins", []), packages_dir / "checkouts", before)
            resolved_file.write_text(json.dumps(resolved, indent=2) + "\n")
        except (OSError, ValueError) as e:
            pinned["error"] = f"packages resolved with exit code {code}, but {resolved_file.name} could not be rewritten: {e}"
    # xcodebuild runs in the source copy, like a release script would, so that relative
    # paths in a recipe's extra arguments mean what they mean in the project's own script.
    notes: List[str] = []
    with open(log_path, "w") as log:
        proc = subprocess.run(cmd, cwd=str(copy), env=env, stdout=log, stderr=subprocess.STDOUT)
    while proc.returncode:
        text = log_path.read_text(errors="replace")
        rule = next((r for r in RETRIES if r[0] in text and r[2] not in notes and not set(r[1]) <= set(cmd)), None)
        if rule is None:
            break
        notes.append(rule[2])
        cmd += rule[1]
        with open(log_path, "a") as log:
            log.write(f"\nrebild: {rule[2]}; building again with {' '.join(rule[1])}\n\n")
            log.flush()
            proc = subprocess.run(cmd, cwd=str(copy), env=env, stdout=log, stderr=subprocess.STDOUT)
    duration = round(time.time() - start, 1)

    record: dict = {
        "tool": "rebild",
        "command": "build",
        "source": str(src_path),
        "source_commit": git_head(src_path),
        "scheme": scheme,
        "configuration": configuration,
        "workdir": str(work),
        "source_root": compiler_path(str(copy)) + "/",
        "derived_root": str(derived) + "/",
        "sign": sign,
        "recipe": (recipe or {}).get("_path"),
        "action": action,
        "packages_pinned": resolved_only,
        "packages_before": pinned,
        "notes": notes,
        "toolchain_checks": checks,
        "xcodebuild": cmd,
        "exit_code": proc.returncode,
        "seconds": duration,
        "log": str(log_path),
        "toolchain": local_toolchain(),
        "packages": resolved_packages(packages_dir),
        "started": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(start)),
    }
    if proc.returncode == 0:
        if action == "archive":
            apps = sorted((archive / "Products" / "Applications").glob("*.app"))
            missing = "archive has no Products/Applications/*.app"
        else:
            apps = sorted((derived / "Build" / "Products").glob("*/*.app"))
            missing = "the build left no Build/Products/*/*.app"
        # A project can install helper apps next to the main one; the scheme name, or
        # the largest app, tells them apart.
        named = [a for a in apps if a.stem == scheme]
        apps = named or sorted(apps, key=_tree_size, reverse=True)
        if not apps:
            record["error"] = missing
        else:
            dest = out_path / apps[0].name
            if dest.exists():
                shutil.rmtree(dest)
            r = bundle.run(["ditto", str(apps[0]), str(dest)])
            if r.returncode:
                raise SystemExit(f"rebild: cannot copy {apps[0]}: {r.stderr.strip()}")
            record["app"] = str(dest)
    else:
        record["error"] = "xcodebuild failed, see the log"
        record["log_tail"] = _tail(log_path, 30)
    (out_path / "build.json").write_text(json.dumps(record, indent=2, default=str) + "\n")
    # The app, the log and build.json are in out: the work directory (DerivedData, package
    # checkouts, the source copy) is several gigabytes that nothing needs any more.
    if not keep_workdir:
        discard_workdir(work)
    return record


def _build_commands(src_path: Path, work: Path, copy: Path, out_path: Path, recipe: dict) -> dict:
    """Run a recipe's commands in the source copy and collect the .app they produce."""
    out_path.mkdir(parents=True, exist_ok=True)
    log_path = out_path / "build.log"
    env = dict(os.environ)
    # Compilers drop temporary files and folders in TMPDIR: keep them in the work directory,
    # which is deleted after the build, instead of the user's temporary folder.
    (work / "tmp").mkdir(exist_ok=True)
    env["TMPDIR"] = str(work / "tmp") + "/"
    env.update({k: str(v) for k, v in (recipe.get("env") or {}).items()})
    env["REBILD_SOURCE"] = env["PWD"] = str(copy)
    checks = check_toolchain(recipe.get("toolchain") or [], str(copy), env)
    start = time.time()
    code = 0
    with open(log_path, "w") as log:
        for c in recipe["commands"]:
            log.write(f"$ {c}\n")
            log.flush()
            code = subprocess.run(["/bin/sh", "-c", c], cwd=str(copy), env=env, stdout=log, stderr=subprocess.STDOUT).returncode
            if code:
                log.write(f"rebild: command failed with exit code {code}\n")
                break
    record: dict = {
        "tool": "rebild",
        "command": "build",
        "source": str(src_path),
        "source_commit": git_head(src_path),
        "workdir": str(work),
        "source_root": str(copy) + "/",
        "recipe": recipe.get("_path"),
        "commands": recipe["commands"],
        "env": recipe.get("env") or {},
        "toolchain_checks": checks,
        "exit_code": code,
        "seconds": round(time.time() - start, 1),
        "log": str(log_path),
        "toolchain": local_toolchain(),
        "packages": [],
        "started": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(start)),
    }
    if code == 0:
        apps = sorted(p for p in copy.glob(recipe["app"]) if p.suffix == ".app" and p.is_dir())
        if len(apps) != 1:
            record["error"] = f"recipe app {recipe['app']!r} matched {len(apps)} .app bundles"
        else:
            dest = out_path / apps[0].name
            if dest.exists():
                shutil.rmtree(dest)
            r = bundle.run(["ditto", str(apps[0]), str(dest)])
            if r.returncode:
                raise SystemExit(f"rebild: cannot copy {apps[0]}: {r.stderr.strip()}")
            record["app"] = str(dest)
    else:
        record["error"] = "a recipe command failed, see the log"
        record["log_tail"] = _tail(log_path, 30)
    (out_path / "build.json").write_text(json.dumps(record, indent=2, default=str) + "\n")
    return record


def _tree_size(path: Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file() and not f.is_symlink())


def _tail(path: Path, n: int) -> List[str]:
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return []
    errors = [line for line in lines if "error:" in line]
    return (errors[-n:] if errors else lines[-n:])


def compiler_path(path: str) -> str:
    """The path as Xcode passes it to the compiler: /private/tmp is shown as /tmp."""
    for real, link in (("/private/tmp/", "/tmp/"), ("/private/var/", "/var/"), ("/private/etc/", "/etc/")):
        if path.startswith(real):
            return link + path[len(real):]
    return path


def source_dirname(workdir: str, root_length: Optional[int], mapped: bool = True) -> str:
    """Name of the source copy inside workdir: "src", or padded to reach root_length."""
    if not root_length:
        return "src"
    seen = compiler_path(workdir.rstrip("/")) if mapped else workdir.rstrip("/")
    base = len(seen) + 2  # the two slashes around the name
    n = root_length - base
    if n < 3:
        raise SystemExit(f"rebild: --root-length {root_length} is too short for work directory {workdir}")
    return ("src-" + "x" * n)[:n] if n > 3 else "src"[:n]


def derived_dirname(workdir: str, derived_length: Optional[int]) -> str:
    """Name of the DerivedData folder inside workdir: padded so that its path, with the final slash, has derived_length characters."""
    if not derived_length:
        return "DerivedData"
    n = derived_length - len(workdir.rstrip("/")) - 2
    if n < 2:
        raise SystemExit(f"rebild: --derived-length {derived_length} is too short for work directory {workdir}")
    return ("DD-" + "x" * n)[:n]


# A build path without a symbolic link in it. Under /private/tmp the compiler sees the app's
# sources as /tmp/... and local Swift packages as /private/tmp/...: two lengths for one folder.
REAL_WORKDIR = "/Users/Shared/rebild"


def alternate_workdir(workdir: str) -> str:
    """A second, deeper build path with a different length, for the path test."""
    return str(Path(workdir + "-elsewhere") / "a" / "much" / "longer" / "path")

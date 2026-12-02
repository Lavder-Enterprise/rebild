"""Propose a build recipe by reading how a project builds its own release.

rebild reads the Xcode schemes, the CI workflows, the release scripts and the build phases of
a source tree, proposes a rebild.json, and lists what will stand in the way of reproducing
the release: steps that live outside the repository, secrets, scripts that read git or the
clock, tools that are not pinned. Nothing is executed. A language model can be asked for a
second proposal from the same material; it is validated and reported, never run.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional

from . import build

CI_GLOBS = [
    ".github/workflows/*.yml",
    ".github/workflows/*.yaml",
    ".gitlab-ci.yml",
    ".circleci/config.yml",
    "bitrise.yml",
    "Makefile",
    "makefile",
    "justfile",
    "Taskfile.yml",
    "fastlane/Fastfile",
    "scripts/*.sh",
    "script/*.sh",
    "Scripts/*.sh",
    "ci/*.sh",
    "*.sh",
]
SIGNING_SETTINGS = re.compile(r"^(CODE_SIGN|DEVELOPMENT_TEAM|PROVISIONING|OTHER_CODE_SIGN_FLAGS|CODE_SIGNING)")
SIGNING_SECRET = re.compile(r"CERT|P12|APPLE|NOTAR|KEYCHAIN|SIGN|TEAM|PROVISION|ASC_|SPARKLE|ED_?KEY|EDDSA|MACOS_|DEVELOPER_ID|GITHUB_TOKEN|GH_TOKEN", re.I)
FIRST_PARTY_ACTIONS = re.compile(r"^(actions|github)/")
BUILD_ACTION_WORDS = re.compile(r"build|archive|export|package", re.I)
NOT_BUILD_ACTIONS = re.compile(r"setup|install|cache|upload|download|attest|provenance", re.I)
SCRIPT_SIGNS = [
    (re.compile(r"\bgit\b[^\n|;]*\b(rev-parse|describe|log|rev-list|show)\b"), "reads git: a shallow clone or another history gives other values"),
    (re.compile(r"\bdate\b(?!\w)"), "reads the clock: the output changes at every build"),
    (re.compile(r"\b(curl|wget)\b"), "downloads at build time"),
    (re.compile(r"PlistBuddy|plutil\s+-(replace|insert)|defaults\s+write"), "writes values into a plist"),
    (re.compile(r"\b(swiftlint|swiftformat|sourcery|swiftgen|ictool|xcodegen|tuist|pod)\b"), "needs a tool that the repository may not pin"),
    (re.compile(r"\b(hostname|whoami)\b|\$\{?(USER|HOSTNAME)\b"), "reads the machine or the user name"),
]


def _read(p: Path, limit: int = 400_000) -> str:
    try:
        return p.read_text(errors="replace")[:limit]
    except OSError:
        return ""


SKIP_DIRS = {".build", "Pods", "Carthage", "SourcePackages", "node_modules", "DerivedData", "vendor", "Vendor", "build", ".git"}


def projects(src: Path) -> List[Path]:
    """The Xcode projects of a checkout: at its root, or up to two folders down (dependencies are skipped)."""
    out = []
    for pattern in ("*.xcodeproj", "*/*.xcodeproj", "*/*/*.xcodeproj"):
        for p in sorted(src.glob(pattern)):
            parts = p.relative_to(src).parts[:-1]
            if not any(x in SKIP_DIRS or x.endswith((".xcodeproj", ".xcworkspace")) for x in parts):
                out.append(p)
    return out


def workspaces(src: Path) -> List[dict]:
    """Workspaces at the root of a checkout, with the projects they open."""
    out = []
    for w in sorted(src.glob("*.xcworkspace")):
        try:
            refs = [r.get("location", "") for r in ET.parse(w / "contents.xcworkspacedata").getroot().iter("FileRef")]
        except (ET.ParseError, OSError):
            continue
        out.append({"workspace": w.name, "projects": [r.split(":", 1)[-1] for r in refs if r.endswith(".xcodeproj")]})
    return out


def sdk_minimum_deployment_target() -> Optional[str]:
    """The lowest macOS deployment target the installed Xcode builds for, from its SDK settings."""
    r = build.bundle.run(["xcrun", "--sdk", "macosx", "--show-sdk-path"])
    try:
        settings = json.loads((Path(r.stdout.strip()) / "SDKSettings.json").read_text())
        return settings["SupportedTargets"]["macosx"]["MinimumDeploymentTarget"]
    except (OSError, ValueError, KeyError):
        return None


def _version_tuple(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v))


def schemes(src: Path) -> List[dict]:
    """Shared Xcode schemes that archive an app, with the configuration their archive action uses."""
    out = []
    files = [f for proj in projects(src) for f in sorted(proj.glob("xcshareddata/xcschemes/*.xcscheme"))]
    for f in files + sorted(src.glob("*.xcworkspace/xcshareddata/xcschemes/*.xcscheme")):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        products = [
            ref.get("BuildableName", "")
            for entry in root.iter("BuildActionEntry")
            if entry.get("buildForArchiving", "YES") == "YES"
            for ref in entry.iter("BuildableReference")
        ]
        archive = root.find("ArchiveAction")
        out.append(
            {
                "scheme": f.stem,
                "container": "/".join(f.parts[len(src.parts):-3]),
                "archive_configuration": archive.get("buildConfiguration") if archive is not None else None,
                "products": products,
                "archives_app": any(p.endswith(".app") for p in products),
            }
        )
    return out


NOT_A_BUILD = {"-exportArchive", "-showBuildSettings", "-resolvePackageDependencies", "-version", "-list", "-showsdks", "-exportLocalizations", "-importLocalizations"}
OTHER_ACTIONS = {"test", "build-for-testing", "test-without-building", "analyze", "clean", "docbuild"}
KEPT_ARGS = {"-clonedSourcePackagesDirPath"}
NO_VALUE_FLAGS = {"-allowProvisioningUpdates", "-quiet", "-verbose", "-skipPackagePluginValidation", "-skipMacroValidation",
                  "-disableAutomaticPackageResolution", "-onlyUsePackageVersionsFromResolvedFile", "-hideShellScriptEnvironment", "-json"}
# A plain `xcodebuild build` is how tests and checks run too: only files that are about releasing count.
RELEASE_FILE = re.compile(r"release|deploy|publish|package|dist|build_app|build-app", re.I)
NOT_RELEASE_FILE = re.compile(r"test|lint|codeql|pr[-_]|check", re.I)


def xcodebuild_calls(text: str, action: str = "archive") -> List[dict]:
    """xcodebuild commands in a script or workflow that archive (or, with action="build", just build) a scheme."""
    out = []
    joined = re.sub(r"\\\s*\n\s*", " ", text)
    for line in joined.splitlines():
        if "xcodebuild" not in line or (action == "archive" and "archive" not in line):
            continue
        cmd = line[line.index("xcodebuild"):]
        cmd = re.split(r"\s(?:\|\||&&|\||>|2>)\s?", cmd)[0]
        try:
            tokens = shlex.split(cmd, posix=True)
        except ValueError:
            tokens = cmd.split()
        if NOT_A_BUILD & set(tokens) or "-scheme" not in tokens:
            continue
        found = "archive" if "archive" in tokens else "other" if OTHER_ACTIONS & set(tokens) else "build"
        if found != action:
            continue
        call: dict = {"line": cmd.strip()[:300], "settings": [], "args": [], "variables": [], "action": action}
        i = 1
        while i < len(tokens):
            t = tokens[i]
            if t in ("-scheme", "-configuration", "-project", "-workspace", "-destination", "-sdk", "-arch") and i + 1 < len(tokens):
                call[t[1:]] = tokens[i + 1]
                i += 2
                continue
            if t in KEPT_ARGS and i + 1 < len(tokens):
                call["args"] += [t, tokens[i + 1]]
                i += 2
                continue
            if re.match(r"^\$[({]?[A-Za-z_]+[)}]?$", t):
                call["variables"].append(t)
                i += 1
                continue
            if t in NO_VALUE_FLAGS:
                i += 1
                continue
            if t.startswith("-") and not t.startswith("-only") and i + 1 < len(tokens) and not tokens[i + 1].startswith("-") and "=" not in tokens[i + 1] and tokens[i + 1] != "archive":
                i += 2
                continue
            if re.match(r"^[A-Z][A-Z0-9_]*=", t) and not SIGNING_SETTINGS.match(t):
                call["settings"].append(t)
            i += 1
        out.append(call)
    return out


def makefile_targets(text: str) -> dict:
    """The recipe lines of each target of a Makefile: {target: text}."""
    out: dict = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z0-9_.-]+)\s*:(?!=)", line)
        if m:
            current = m.group(1)
            out[current] = ""
        elif current and line.startswith("\t"):
            out[current] += line[1:] + "\n"
        elif line.strip() and not line.startswith("#"):
            current = None
    return out


def build_phase_scripts(src: Path) -> List[dict]:
    """Shell script build phases of the Xcode projects, with what makes them hard to reproduce."""
    out = []
    for pbx in [p / "project.pbxproj" for p in projects(src)]:
        text = _read(pbx, 5_000_000)
        for m in re.finditer(r"/\* ([^*]+?) \*/ = \{\s*isa = PBXShellScriptBuildPhase;(.*?)\n\t\t\};", text, re.S):
            name, body = m.group(1), m.group(2)
            sm = re.search(r'shellScript = (\(.*?\n\t\t\t\);|"(?:[^"\\]|\\.)*";)', body, re.S)
            script = sm.group(1) if sm else ""
            script = script.replace("\\n", "\n").replace('\\"', '"')
            signs = sorted({label for rx, label in SCRIPT_SIGNS if rx.search(script)})
            out.append({"project": pbx.parent.name, "phase": name, "signs": signs})
    return out


def _tauri(src: Path, install: str, release: Optional[dict]) -> dict:
    """A recipe for a Tauri project, from its configuration, its workflows and the release binary."""
    conf = _read(src / "src-tauri" / "tauri.conf.json")
    workflows = "".join(_read(f) for f in sorted(src.glob(".github/workflows/*.y*ml")))
    targets = re.findall(r"--target[ =]([a-z0-9_]+-apple-darwin)", workflows)
    target = "universal-apple-darwin" if "universal-apple-darwin" in targets else (targets[0] if targets else None)
    commands, findings = [], []
    # The web part often lives in its own folder (a submodule) with its own lockfile.
    m = re.search(r'"beforeBuildCommand"\s*:\s*"cd ([A-Za-z0-9_./-]+) &&', conf)
    if m and (src / m.group(1) / "package-lock.json").is_file():
        commands.append(f"cd {m.group(1)} && npm ci")
    elif m and (src / ".gitmodules").is_file() and not (src / m.group(1) / "package.json").is_file():
        commands.append(f"cd {m.group(1)} && npm ci")
    if (src / ".gitmodules").is_file():
        findings.append(("source", "the source has git submodules: clone it with --recurse-submodules"))
    commands.append(install)
    build = "npm run tauri build -- --bundles app" + (f" --target {target}" if target else "")
    app = f"src-tauri/target/{target + '/' if target else ''}release/bundle/macos/*.app"
    if '"pubkey"' in conf or "createUpdaterArtifacts" in conf:
        findings.append(("secrets", "tauri build signs the updater archive with the maintainers' private key (TAURI_SIGNING_PRIVATE_KEY) and fails without it, "
                         "after the app bundle is complete: the proposed command accepts that failure when the app is there"))
        build += f" || test -d {app.replace('*.app', '') }" + "*.app"
    commands.append(build)
    node = next((_read(src / n).strip().lstrip("v") for n in (".node-version", ".nvmrc") if (src / n).is_file()), "")
    toolchain = [("node --version", f"v{node}" if node else "")]
    commits = (release or {}).get("rustc_commits") or []
    if commits:
        toolchain.append(("rustc --version --verbose", f"commit-hash: {commits[0]}"))
    else:
        toolchain.append(("rustc --version", ""))
    if not list(src.glob("**/rust-toolchain*")) and re.search(r"rust-toolchain@stable|toolchain:\s*stable|rustup (update|default) stable", workflows):
        findings.append(("toolchain", "CI takes the stable Rust of the day and no rust-toolchain file pins it: the release binary names the compiler commit (rebild inspect)"))
    if target == "universal-apple-darwin":
        toolchain.append(("rustup target list --installed", "x86_64-apple-darwin"))
    findings.append(("toolchain", "Apple's linker and SDK are part of the toolchain of a Rust app: rebild reads them from the release (LC_BUILD_VERSION), the recipe cannot install them"))
    return {"system": "Tauri", "commands": commands, "app": app, "toolchain": toolchain, "findings": findings}


def other_build_systems(src: Path, release: Optional[dict] = None) -> List[dict]:
    """Recipes for common non-Xcode build systems. Proposals from file names; only the Tauri one was tried on a real app."""
    out = []
    pkg = src / "package.json"
    if pkg.is_file():
        try:
            data = json.loads(_read(pkg))
        except ValueError:
            data = {}
        deps = {**(data.get("dependencies") or {}), **(data.get("devDependencies") or {})}
        scripts = data.get("scripts") or {}
        install = "npm ci" if (src / "package-lock.json").is_file() else "yarn install --frozen-lockfile" if (src / "yarn.lock").is_file() else "pnpm install --frozen-lockfile" if (src / "pnpm-lock.yaml").is_file() else "npm install"
        if (src / "src-tauri" / "tauri.conf.json").is_file() or "@tauri-apps/cli" in deps:
            out.append(_tauri(src, install, release))
        elif any(d in deps for d in ("electron-builder", "@electron-forge/cli", "electron-packager", "electron")):
            name = next((s for s in ("make", "dist", "build:mac", "package", "build") if s in scripts), "build")
            app = "out/*/*.app" if "@electron-forge/cli" in deps else "dist/mac*/*.app"
            out.append({"system": "Electron", "commands": [install, f"npm run {name}"], "app": app, "toolchain": ["node --version"]})
    specs = sorted(src.glob("*.spec"))
    if specs and "Analysis(" in _read(specs[0]):
        out.append({"system": "PyInstaller", "commands": [f"pyinstaller --noconfirm {specs[0].name}"], "app": "dist/*.app", "toolchain": ["python3 --version", "pyinstaller --version"]})
    cmake = _read(src / "CMakeLists.txt")
    if "MACOSX_BUNDLE" in cmake or "qt_add_executable" in cmake:
        out.append({"system": "CMake" + (" with Qt" if "Qt" in cmake else ""), "commands": ["cmake -S . -B build -DCMAKE_BUILD_TYPE=Release", "cmake --build build --config Release"], "app": "build/**/*.app", "toolchain": ["cmake --version"]})
    if (src / "pubspec.yaml").is_file() and (src / "macos").is_dir():
        out.append({"system": "Flutter", "commands": ["flutter pub get", "flutter build macos --release"], "app": "build/macos/Build/Products/Release/*.app", "toolchain": ["flutter --version"]})
    return out


def _scheme_score(name: str, release: Optional[dict]) -> int:
    """How well a scheme name fits the published app: 2 when it is the app's name plus a component the
    release contains (MyApp-Sparkle, and the release ships Sparkle.framework), 1 when it is the app's name."""
    if not release or not release.get("name"):
        return 0
    stem = release["name"][:-4] if release["name"].endswith(".app") else release["name"]
    if name == stem:
        return 1
    shipped = {Path(n.get("path", "")).stem.lower() for n in release.get("nested_bundles") or []}
    extra = re.split(r"[\s_-]+", name[len(stem):].strip(" _-").lower()) if name.startswith(stem) else []
    return 2 if extra and all(x in shipped for x in extra) else 0


def propose(src: str, release: Optional[dict] = None, sdk_minimum: Optional[str] = None) -> dict:
    """Read the source tree and propose a recipe. release is an `inspect` report of the published app, if any.

    sdk_minimum is the lowest deployment target the installed Xcode supports (read from the SDK when not given).
    """
    root = Path(src).expanduser().resolve()
    findings: List[dict] = []
    sources: List[str] = []

    def note(kind: str, text: str, where: str = "") -> None:
        findings.append({"kind": kind, "text": text, "where": where})

    sch = schemes(root)
    app_schemes = [s for s in sch if s["archives_app"]]
    calls: List[dict] = []
    build_calls: List[dict] = []
    made: set = set()  # make targets that the CI workflows run
    version_from_ci = False
    xcode_pins, runners, secrets, external = set(), set(), {}, {}
    for pattern in CI_GLOBS:
        for f in sorted(root.glob(pattern)):
            if not f.is_file():
                continue
            rel = str(f.relative_to(root))
            text = _read(f)
            sources.append(rel)
            if f.name.lower() == "makefile":
                # Each target is a separate command: the release workflow says which one it runs.
                for target, body in makefile_targets(text).items():
                    for c in xcodebuild_calls(body) + xcodebuild_calls(body, "build"):
                        c.update({"file": rel, "make_target": target})
                        (calls if c["action"] == "archive" else build_calls).append(c)
            else:
                name = Path(rel).name
                plain = xcodebuild_calls(text, "build") if RELEASE_FILE.search(name) and not NOT_RELEASE_FILE.search(name) else []
                for c in xcodebuild_calls(text) + plain:
                    c["file"] = rel
                    (calls if c["action"] == "archive" else build_calls).append(c)
                if ".github/workflows" in rel or rel.endswith(".yml"):
                    made.update(re.findall(r"\bmake\s+(?:-\S+\s+)*([A-Za-z0-9_.-]+)", text) if "release" in rel.lower() else [])
            if re.search(r"(CURRENT_PROJECT_VERSION|MARKETING_VERSION)\s*=\s*[\"']?\$", text):
                version_from_ci = True
            xcode_pins.update(re.findall(r"xcode-version:\s*['\"]?([^'\"\s#]+)", text))
            xcode_pins.update(re.findall(r"Xcode[_-]([0-9][0-9.]*)(?:\.app|[_-]beta)", text))
            runners.update(re.findall(r"runs-on:\s*\[?\s*['\"]?([A-Za-z0-9._-]+)", text))
            builds_here = bool(xcodebuild_calls(text)) or bool(re.search(r"\bmake\s+\S*(archive|release|build)", text))
            for ref in re.findall(r"uses:\s*['\"]?([^'\"\s#]+)", text):
                name = ref.split("@")[0]
                if not ref.startswith("./") and not FIRST_PARTY_ACTIONS.match(ref) and BUILD_ACTION_WORDS.search(name) and not NOT_BUILD_ACTIONS.search(name):
                    external.setdefault(name, []).append(rel)
                    builds_here = True
            if builds_here:
                # Only the workflows that build the app matter for reproducing it.
                for name in re.findall(r"secrets\.([A-Z][A-Z0-9_]+)", text):
                    secrets.setdefault(name, rel)

    # What stands in the way.
    for ref, files in sorted(external.items()):
        note("external-step", f"a build step runs in an action or workflow outside this repository: {ref}", ", ".join(sorted(set(files))))
    # A Makefile lists every way to build; keep the targets the release workflow runs, when it runs any.
    if any(c.get("make_target") in made for c in calls + build_calls):
        calls = [c for c in calls if c.get("make_target", "") in made or "make_target" not in c]
        build_calls = [c for c in build_calls if c.get("make_target", "") in made or "make_target" not in c]
    if not calls and build_calls:
        note("release-process", "the release is made with `xcodebuild build`, not `archive`: the app is taken from the build products", build_calls[0]["file"])
    elif not calls and not external:
        note("release-process", "no workflow or script in the repository builds the release: how it is built is not written down here")
    other_secrets = sorted(n for n in secrets if not SIGNING_SECRET.search(n))
    if other_secrets:
        note("secrets", "the release workflow uses secrets that are not about signing: " + ", ".join(other_secrets), secrets[other_secrets[0]])
    signing = sorted(n for n in secrets if SIGNING_SECRET.search(n))
    if signing:
        note("signing", f"{len(signing)} signing or notarization secrets are used; rebild does not need them, it removes signatures")
    pins = {p for p in xcode_pins if p not in ("latest", "latest-stable")}
    if any(p in ("latest", "latest-stable") for p in xcode_pins) or (calls and not pins):
        note("toolchain", "CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)")
    seen = set()
    for s in build_phase_scripts(root):
        for sign in s["signs"]:
            if (s["phase"], sign) not in seen:
                seen.add((s["phase"], sign))
                note("build-script", f"build phase «{s['phase']}» {sign}", s["project"])
    found_projects = projects(root)
    pbx_text = "".join(_read(p / "project.pbxproj", 5_000_000) for p in found_projects)
    unpinned = bool(found_projects) and "XCRemoteSwiftPackageReference" in pbx_text and not any(
        (c / sub).is_file()
        for c in found_projects + sorted(root.glob("*.xcworkspace"))
        for sub in ("project.xcworkspace/xcshareddata/swiftpm/Package.resolved", "xcshareddata/swiftpm/Package.resolved")
    )
    if unpinned:
        note("dependencies", "Swift packages are used but no Package.resolved is committed: dependency versions are not pinned, a rebuild gets the versions of its own day (use --packages-before with the date of the release)")
    branches = sorted(set(re.findall(r"branch = ([^;]+);\s*kind = branch;", pbx_text)))
    if branches:
        note("dependencies", f"{len(re.findall(r'kind = branch;', pbx_text))} package references follow a branch ({', '.join(branches)}), not a version")
    # Only when every target says so: a project-level value is often overridden by the targets.
    all_targets = re.findall(r"MACOSX_DEPLOYMENT_TARGET = ([^;]+);", pbx_text)
    targets = sorted({m for m in all_targets if re.fullmatch(r"[0-9.]+", m)}, key=_version_tuple)
    sdk_minimum = sdk_minimum or (sdk_minimum_deployment_target() if targets else None)
    if targets and len(targets) == len(set(all_targets)) and sdk_minimum and _version_tuple(targets[-1]) < _version_tuple(sdk_minimum):
        note("toolchain", f"the project targets macOS {targets[0]}; the installed Xcode builds for {sdk_minimum} or later and refuses it: this project needs the older Xcode that built the release")

    # The proposal.
    recipe: dict = {}
    alternatives: List[dict] = []
    if app_schemes or calls or build_calls:
        just_builds = not calls and bool(build_calls)
        calls = calls or build_calls
        ci_schemes = [c.get("scheme") for c in calls if c.get("scheme") and "$" not in c["scheme"]]
        names = [s["scheme"] for s in app_schemes]
        scheme = next((s for s in ci_schemes if s in names), None) or (names[0] if len(names) == 1 else None) or (ci_schemes[0] if ci_schemes else None)
        if not scheme and names:
            scheme = max(names, key=lambda n: (_scheme_score(n, release), -names.index(n)))
        xc: dict = {"scheme": scheme}
        calls.sort(key=lambda c: ("release" not in c["file"].lower(), c["file"]))
        call = next((c for c in calls if c.get("scheme") == scheme), calls[0] if calls else None)
        info = next((s for s in app_schemes if s["scheme"] == scheme), None)
        if call:
            cfg = call.get("configuration")
            if cfg and "$" not in cfg and (not info or cfg != info["archive_configuration"]):
                xc["configuration"] = cfg
            settings = [s for s in call["settings"] if "$" not in s]
            if settings:
                xc["settings"] = settings
            hidden = [s.split("=")[0] for s in call["settings"] if "$" in s] + call["variables"]
            if hidden:
                note("variables", "the build command takes settings from variables rebild cannot see: " + ", ".join(hidden), call["file"])
            if call["args"]:
                xc["args"] = call["args"]
            if just_builds:
                xc["action"] = "build"
            if version_from_ci and release and release.get("build") and release.get("version"):
                # The version is computed in CI (often from the number of commits): take it from the release.
                xc["settings"] = xc.get("settings", []) + [f"CURRENT_PROJECT_VERSION={release['build']}", f"MARKETING_VERSION={release['version']}"]
                note("variables", f"the version and build number are computed in CI: taken from the release ({release['version']}, {release['build']})", call["file"])
        container = info["container"] if info else (call or {}).get("project") or (call or {}).get("workspace")
        if container and container.endswith(".xcworkspace"):
            xc["workspace"] = container
        elif container and "/" in container:
            # The project is in a subfolder: use the root workspace that opens it, if there is one.
            ws = next((w["workspace"] for w in workspaces(root) if container in w["projects"]), None)
            xc.update({"workspace": ws} if ws else {"project": container})
        elif container and len([p for p in found_projects if p.parent == root]) > 1:
            xc["project"] = container
        if unpinned:
            xc["resolve_packages"] = True
            if release and release.get("built"):
                xc["packages_before"] = release["built"]
        recipe["xcodebuild"] = xc
        if len(names) > 1:
            note("schemes", "several schemes archive an app: " + ", ".join(names) + f"; proposed {scheme}")
        if release and release.get("toolchain", {}).get("DTXcodeBuild"):
            recipe["toolchain"] = [{"command": "xcodebuild -version", "expect": f"Build version {release['toolchain']['DTXcodeBuild']}"}]
        recipe["notes"] = "Proposed by rebild from the Xcode schemes" + (f" and {call['file']}" if call else "") + ". Check it against how the release is really built."
    for alt in other_build_systems(root, release):
        checks = [{"command": c, "expect": ""} if isinstance(c, str) else {"command": c[0], "expect": c[1]} for c in alt["toolchain"]]
        r = {"commands": alt["commands"], "app": alt["app"], "toolchain": checks, "notes": f"Proposed by rebild for a {alt['system']} project from its files. Check it, and fill in the tool versions it could not read."}
        for kind, text in alt.get("findings", []):
            note(kind, text)
        if not recipe:
            recipe = r
        else:
            alternatives.append(r)
    if not recipe:
        note("unknown", "no Xcode scheme and no known build system found: write the recipe by hand")
    return {
        "tool": "rebild",
        "command": "recipe",
        "source": str(root),
        "recipe": recipe,
        "alternatives": alternatives,
        "findings": findings,
        "evidence": {
            "schemes": sch,
            "archive_commands": calls,
            "make_targets_run_by_release_workflows": sorted(made),
            "xcode_versions_in_ci": sorted(xcode_pins),
            "runners": sorted(runners),
            "files_read": sources,
        },
        "model": None,
    }


PROMPT = """You help reproduce the release build of a macOS app. Below is what a tool found in the
project's CI files and Xcode schemes, and the recipe it proposes. Answer with one JSON object
and nothing else: a recipe in the same format, corrected if the material shows the release is
built differently. Allowed keys: "xcodebuild" (scheme, project, workspace, configuration,
settings) or "commands" with "app", plus "env", "toolchain" (command, expect) and "notes".
Never include signing identities, team ids, secrets or network downloads. If you are not
sure, return the proposed recipe unchanged and say why in "notes".

Material:
"""


def ask_model(command: str, proposal: dict, timeout: int = 300) -> dict:
    material = {k: proposal[k] for k in ("recipe", "findings", "evidence")}
    prompt = PROMPT + json.dumps(material, indent=1, default=str)[:20000] + "\n"
    try:
        r = subprocess.run(shlex.split(command), input=prompt, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"command": command, "error": str(e)}
    if r.returncode:
        return {"command": command, "error": (r.stderr.strip() or f"exit code {r.returncode}")[:300]}
    m = re.search(r"\{.*\}", r.stdout, re.S)
    try:
        recipe = json.loads(m.group(0)) if m else None
    except ValueError:
        recipe = None
    if not isinstance(recipe, dict):
        return {"command": command, "error": "the model did not answer with a JSON object"}
    problems = validate(recipe)
    return {"command": command, "recipe": recipe, "problems": problems, "same_as_proposed": recipe == proposal["recipe"]}


def validate(recipe: dict) -> List[str]:
    """Why a recipe would be refused, as a list (empty when it is acceptable)."""
    problems = []
    unknown = set(recipe) - build.RECIPE_KEYS
    if unknown:
        problems.append("unknown keys: " + ", ".join(sorted(unknown)))
    if not (recipe.get("commands") or recipe.get("xcodebuild")):
        problems.append('needs "commands" or "xcodebuild"')
    if recipe.get("commands") and not recipe.get("app"):
        problems.append('"commands" needs "app"')
    text = json.dumps(recipe)
    if re.search(r"CODE_SIGN_IDENTITY|DEVELOPMENT_TEAM|Developer ID", text):
        problems.append("contains signing settings")
    if re.search(r"\b(curl|wget)\b", text):
        problems.append("downloads from the network")
    return problems


def recipe_md(p: dict) -> List[str]:
    out = [f"# rebild recipe: {Path(p['source']).name}", "", "## Proposed rebild.json", "", "```json", json.dumps(p["recipe"], indent=2), "```", ""]
    for alt in p["alternatives"]:
        out += ["Another build system was found too:", "", "```json", json.dumps(alt, indent=2), "```", ""]
    out += ["## What can stand in the way", ""]
    if p["findings"]:
        out += [f"- **{f['kind']}**: {f['text']}" + (f" ({f['where']})" if f["where"] else "") for f in p["findings"]]
    else:
        out += ["Nothing found."]
    ev = p["evidence"]
    out += ["", "## What was read", ""]
    out += [f"- Schemes: " + (", ".join(f"{s['scheme']} (archives {'an app' if s['archives_app'] else 'no app'}, {s['archive_configuration']})" for s in ev["schemes"]) or "none")]
    out += [f"- Archive commands in CI: " + ("; ".join(f"`{c['line']}` in {c['file']}" for c in ev["archive_commands"][:5]) or "none")]
    out += [f"- Xcode versions named in CI: {', '.join(ev['xcode_versions_in_ci']) or 'none'}; runners: {', '.join(ev['runners']) or 'none'}"]
    out += [f"- Files read: {', '.join(ev['files_read']) or 'none'}"]
    m = p.get("model")
    if m:
        out += ["", "## Second proposal, from a language model", ""]
        if m.get("error"):
            out += [f"The model command failed: {m['error']}"]
        else:
            out += [f"_From `{m['command']}`. Not run and not verified: test it with `rebild verify --recipe`._", ""]
            out += ["Same as the proposal above." if m["same_as_proposed"] else "```json\n" + json.dumps(m["recipe"], indent=2) + "\n```"]
            if m["problems"]:
                out += ["", "rebild would refuse it: " + "; ".join(m["problems"]) + "."]
    out += ["", "Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`."]
    return out

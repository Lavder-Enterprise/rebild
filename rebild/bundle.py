"""Open app bundles from .app, .zip or .dmg, inspect them and strip their signatures."""

from __future__ import annotations

import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional

from . import macho

# Info.plist keys that describe the build machine and toolchain, not the app.
ENV_PLIST_KEYS = (
    "BuildMachineOSBuild",
    "DTCompiler",
    "DTPlatformBuild",
    "DTPlatformName",
    "DTPlatformVersion",
    "DTSDKBuild",
    "DTSDKName",
    "DTXcode",
    "DTXcodeBuild",
)

# Files that only exist because of signing, notarization or provisioning.
SIGNING_DIRS = {"_CodeSignature"}
SIGNING_FILES = {"CodeResources", "embedded.provisionprofile", "embedded.mobileprovision"}

BUNDLE_SUFFIXES = (".app", ".framework", ".xpc", ".appex", ".bundle", ".plugin", ".kext", ".systemextension")


def run(cmd: List[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kw)


class Opened:
    """An app bundle ready to read. Use as a context manager to clean up temporary copies."""

    def __init__(self, source: Path, app: Path, container: str, tmp: Optional[str] = None, extra: Optional[dict] = None):
        self.source = source
        self.app = app
        self.container = container
        self._tmp = tmp
        self.extra = extra or {}

    def __enter__(self) -> "Opened":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        if self._tmp and os.path.isdir(self._tmp):
            shutil.rmtree(self._tmp, ignore_errors=True)
            self._tmp = None


def _find_app(root: Path) -> Path:
    apps = sorted(p for p in root.iterdir() if p.suffix == ".app" and p.is_dir() and not p.is_symlink())
    if not apps:
        apps = sorted(p for p in root.rglob("*.app") if p.is_dir() and not p.is_symlink())
        apps = [a for a in apps if not any(parent.suffix == ".app" for parent in a.parents)]
    if not apps:
        raise SystemExit(f"rebild: no .app found in {root}")
    return apps[0]


def open_input(path: str, workdir: Optional[str] = None) -> Opened:
    """Return the app inside path. .zip and .dmg are copied to a temporary directory first."""
    src = Path(path).expanduser().resolve()
    if src.is_dir() and src.suffix == ".app":
        return Opened(src, src, "app")
    tmp = tempfile.mkdtemp(prefix="rebild-open-", dir=workdir)
    out = Path(tmp) / "content"
    out.mkdir()
    if src.suffix == ".zip":
        r = run(["ditto", "-x", "-k", str(src), str(out)])
        if r.returncode:
            shutil.rmtree(tmp, ignore_errors=True)
            raise SystemExit(f"rebild: cannot extract {src}: {r.stderr.strip()}")
        return Opened(src, _find_app(out), "zip", tmp)
    if src.suffix == ".dmg":
        mnt = Path(tmp) / "mnt"
        mnt.mkdir()
        r = subprocess.run(
            ["hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", str(mnt), str(src)],
            input="Y\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if r.returncode:
            shutil.rmtree(tmp, ignore_errors=True)
            raise SystemExit(f"rebild: cannot attach {src}: {r.stderr.strip()}")
        try:
            items = sorted(
                str(x.relative_to(mnt)) + ("@ -> " + os.readlink(x) if x.is_symlink() else "/" if x.is_dir() else "")
                for x in mnt.iterdir()
            )
            app = _find_app(mnt)
            dest = out / app.name
            r = run(["ditto", str(app), str(dest)])
            if r.returncode:
                raise SystemExit(f"rebild: cannot copy {app}: {r.stderr.strip()}")
        finally:
            run(["hdiutil", "detach", str(mnt)])
        extra = {"dmg_signature": codesign_info(src), "dmg_items": items}
        return Opened(src, dest, "dmg", tmp, extra)
    shutil.rmtree(tmp, ignore_errors=True)
    raise SystemExit(f"rebild: unsupported input {src} (expected .app, .zip or .dmg)")


def read_plist(path: Path) -> Optional[dict]:
    try:
        with open(path, "rb") as f:
            return plistlib.load(f)
    except Exception:
        return None


def codesign_info(path: Path) -> dict:
    r = run(["codesign", "-dvvv", str(path)])
    text = r.stderr
    if "not signed at all" in text:
        return {"signed": False}
    info: dict = {"signed": r.returncode == 0}
    authorities = re.findall(r"^Authority=(.*)$", text, re.M)
    if authorities:
        info["authority"] = authorities
    for key, label in (
        ("TeamIdentifier", "team"),
        ("Identifier", "identifier"),
        ("Timestamp", "timestamp"),
        ("Signature", "signature"),
    ):
        m = re.search(rf"^{key}=(.*)$", text, re.M)
        if m:
            info[label] = m.group(1).strip()
    m = re.search(r"^CodeDirectory .*flags=(0x[0-9a-f]+)\(([^)]*)\)", text, re.M)
    if m:
        info["flags"] = m.group(2) or m.group(1)
    return info


def cdhashes(path: Path, archs: List[str]) -> Dict[str, str]:
    """The CDHash of each architecture, the identity cdhash-verify compares."""
    out = {}
    for arch in archs:
        r = run(["codesign", "-dvvv", "-a", arch, str(path)])
        m = re.search(r"^CDHash=([0-9a-f]+)$", r.stderr, re.M)
        if m:
            out[arch] = m.group(1)
    return out


def gatekeeper(app: Path) -> dict:
    """codesign --verify, spctl --assess and stapler validate, as a release verifier runs them."""
    out = {}
    r = run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", str(app)])
    # codesign prefixes its message with the path, which here is a temporary copy.
    out["codesign_verify"] = "valid" if r.returncode == 0 else (r.stderr.strip().splitlines() or ["failed"])[-1].replace(f"{app}: ", "")
    r = run(["spctl", "--assess", "--type", "execute", "-vv", str(app)])
    text = r.stderr.strip()
    m = re.search(r"source=(.*)", text)
    out["spctl"] = ("accepted" if r.returncode == 0 else "rejected") + (f", source={m.group(1)}" if m else "")
    r = run(["xcrun", "stapler", "validate", str(app)])
    out["stapler"] = "ticket valid" if r.returncode == 0 else "no valid stapled ticket"
    return out


def attestation(path: str, repo: str) -> dict:
    """Verify a GitHub build provenance attestation of the release file with `gh attestation verify`.

    Uses <file>.intoto.jsonl next to the file when present, otherwise asks GitHub. The
    attestation says which workflow built the file from which commit; rebild compares
    that commit with the source it rebuilt.
    """
    import json as _json

    cmd = ["gh", "attestation", "verify", str(path), "--repo", repo, "--format", "json"]
    bundle_file = Path(str(path) + ".intoto.jsonl")
    if bundle_file.is_file():
        cmd += ["--bundle", str(bundle_file)]
    try:
        r = run(cmd)
    except FileNotFoundError:
        return {"verified": False, "error": "gh is not installed"}
    if r.returncode:
        return {"verified": False, "error": (r.stderr.strip().splitlines() or ["failed"])[-1]}
    try:
        results = _json.loads(r.stdout)
    except ValueError:
        return {"verified": False, "error": "unreadable gh output"}
    out = {"verified": True, "bundle": str(bundle_file) if bundle_file.is_file() else "GitHub", "attestations": []}
    for v in results:
        res = v.get("verificationResult", {})
        cert = res.get("signature", {}).get("certificate", {})
        out["attestations"].append(
            {
                "source_repository": cert.get("sourceRepositoryURI"),
                "source_ref": cert.get("sourceRepositoryRef"),
                "source_commit": cert.get("sourceRepositoryDigest"),
                "signer_workflow": cert.get("buildSignerURI"),
                "subjects": [x.get("digest", {}).get("sha256") for x in res.get("statement", {}).get("subject", [])],
            }
        )
    return out


def main_executable(app: Path) -> Optional[Path]:
    info = read_plist(app / "Contents" / "Info.plist") or {}
    name = info.get("CFBundleExecutable")
    if name:
        p = app / "Contents" / "MacOS" / name
        if p.exists():
            return p
    return None


def iter_files(root: Path):
    """Yield every path under root (files, symlinks, directories), sorted, relative to root."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        base = Path(dirpath)
        for name in sorted(dirnames + filenames):
            yield (base / name).relative_to(root)


def nested_code(app: Path) -> List[dict]:
    """Every nested bundle and every Mach-O file inside the app."""
    items = []
    for rel in iter_files(app):
        p = app / rel
        if p.is_symlink():
            continue
        if p.is_dir() and p.suffix in BUNDLE_SUFFIXES:
            items.append({"path": str(rel), "kind": p.suffix.lstrip(".")})
        elif p.is_file() and macho.is_macho_file(p):
            try:
                slices = macho.parse_file(p)
                archs = [s.arch for s in slices]
            except macho.MachOError:
                archs = []
            items.append({"path": str(rel), "kind": "mach-o", "archs": archs})
    return items


def toolchain(info: dict) -> dict:
    return {k: info.get(k) for k in ENV_PLIST_KEYS if k in info}


def build_time(app: Path) -> Optional[int]:
    """When the app was built, from the timestamp actool writes into Assets.car (None when there is none)."""
    car = app / "Contents" / "Resources" / "Assets.car"
    if not car.is_file():
        return None
    r = run(["assetutil", "--info", str(car)])
    try:
        stamp = next(x["Timestamp"] for x in json.loads(r.stdout) if isinstance(x, dict) and "Timestamp" in x)
        return int(stamp) or None
    except (ValueError, StopIteration, TypeError):
        return None


def inspect_app(app: Path) -> dict:
    info = read_plist(app / "Contents" / "Info.plist") or {}
    exe = main_executable(app)
    report: dict = {
        "name": app.name,
        "bundle_id": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleShortVersionString"),
        "build": info.get("CFBundleVersion"),
        "minimum_os": info.get("LSMinimumSystemVersion"),
        "toolchain": toolchain(info),
        "notarization_ticket": (app / "Contents" / "CodeResources").is_file(),
        "signature": codesign_info(app),
    }
    built = build_time(app)
    if built:
        report["built"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(built))
    if report["signature"].get("signed"):
        report["gatekeeper"] = gatekeeper(app)
    if exe is not None:
        slices = macho.parse_file(exe)
        report["executable"] = str(exe.relative_to(app))
        report["archs"] = [s.arch for s in slices]
        if report["signature"].get("signed"):
            report["cdhash"] = cdhashes(app, report["archs"])
        report["slices"] = [
            {"arch": s.arch, "uuid": s.uuid, "build_version": s.build_version, "signed": s.code_signature is not None}
            for s in slices
        ]
        # A Rust binary names the compiler that built it in the paths of its standard library.
        try:
            rustc = sorted({m.decode() for m in re.findall(rb"/rustc/([0-9a-f]{40})/", exe.read_bytes())}) if exe.stat().st_size < 512 * 1024 * 1024 else []
        except OSError:
            rustc = []
        if rustc:
            report["rustc_commits"] = rustc
        paths = sorted({p for s in slices for p in s.leaked_paths()})
        report["leaked_paths"] = {"count": len(paths), "roots": macho.path_roots(paths), "examples": paths[:10]}
    all_paths = set()
    for item in nested_code(app):
        if item["kind"] == "mach-o":
            try:
                all_paths.update(x for sl in macho.parse_file(app / item["path"]) for x in sl.leaked_paths())
            except macho.MachOError:
                pass
    report["all_build_paths"] = sorted(p for p in all_paths if "/SourcePackages/" not in p and "/DerivedData/" not in p)
    nested = nested_code(app)
    report["nested_bundles"] = [n for n in nested if n["kind"] != "mach-o"]
    report["macho_files"] = [n for n in nested if n["kind"] == "mach-o"]
    return report


def inspect(path: str) -> dict:
    with open_input(path) as opened:
        report = inspect_app(opened.app)
        report["input"] = {"path": str(opened.source), "container": opened.container}
        if opened.source.is_file():
            # The identity of the release file as distributed: what an attestation is about.
            h = hashlib.sha256()
            with open(opened.source, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            report["input"].update({"sha256": h.hexdigest(), "size": opened.source.stat().st_size})
        report["input"].update(opened.extra)
        return report


def strip_signatures(app: Path) -> dict:
    """Remove code signatures, notarization tickets and provisioning profiles, in place.

    Every Mach-O loses its LC_CODE_SIGNATURE through `codesign --remove-signature`;
    _CodeSignature directories, CodeResources files (the stapled ticket) and embedded
    provisioning profiles are deleted.
    """
    removed: List[str] = []
    stripped = 0
    failures: List[dict] = []
    for rel in list(iter_files(app)):
        p = app / rel
        if p.is_symlink() or not p.exists():
            continue
        if p.is_dir() and p.name in SIGNING_DIRS:
            shutil.rmtree(p)
            removed.append(str(rel) + "/")
            continue
        if p.is_file() and p.name in SIGNING_FILES and "_CodeSignature" not in rel.parts:
            p.unlink()
            removed.append(str(rel))
            continue
    for rel in list(iter_files(app)):
        p = app / rel
        if p.is_symlink() or not p.is_file() or not macho.is_macho_file(p):
            continue
        try:
            slices = macho.parse_file(p)
        except macho.MachOError as e:
            failures.append({"path": str(rel), "error": str(e)})
            continue
        if not any(s.code_signature for s in slices):
            continue
        mode = p.stat().st_mode
        os.chmod(p, mode | 0o200)
        r = run(["codesign", "--remove-signature", str(p)])
        os.chmod(p, mode)
        left = [s.arch for s in macho.parse_file(p) if s.code_signature]
        if r.returncode or left:
            failures.append({"path": str(rel), "error": (r.stderr.strip() or f"signature left on {left}")})
        else:
            stripped += 1
    patched = relaid = 0
    for rel in list(iter_files(app)):
        p = app / rel
        if p.is_symlink() or not p.is_file() or not macho.is_macho_file(p):
            continue
        mode = p.stat().st_mode
        os.chmod(p, mode | 0o200)
        try:
            patched += macho.normalize_linkedit_vmsize(p)
            relaid += macho.normalize_universal(p)
        except macho.MachOError:
            pass
        finally:
            os.chmod(p, mode)
    return {
        "signatures_removed": stripped,
        "files_removed": removed,
        "linkedit_vmsize_normalized": patched,
        "universal_headers_normalized": relaid,
        "failures": failures,
    }


def copy_tree(src: Path, dest: Path) -> None:
    r = run(["ditto", "--norsrc", "--noextattr", "--noqtn", "--noacl", str(src), str(dest)])
    if r.returncode:
        raise SystemExit(f"rebild: cannot copy {src}: {r.stderr.strip()}")


def plist_kind(path: Path) -> Optional[str]:
    try:
        with open(path, "rb") as f:
            head = f.read(8)
    except OSError:
        return None
    if head.startswith(b"bplist"):
        return "binary"
    if head.startswith(b"<?xml") or head.startswith(b"<plist"):
        return "xml"
    return None


def dict_diff(a: dict, b: dict) -> Dict[str, list]:
    keys = sorted(set(a) | set(b), key=str)
    out: Dict[str, list] = {}
    for k in keys:
        va, vb = a.get(k, "<absent>"), b.get(k, "<absent>")
        if va != vb:
            out[str(k)] = [_short(va), _short(vb)]
    return out


def _short(v, limit: int = 120):
    if isinstance(v, (bytes, bytearray)):
        return f"<{len(v)} bytes>"
    if isinstance(v, (dict, list)):
        s = repr(v)
        return s if len(s) <= limit else s[:limit] + "..."
    if isinstance(v, str) and len(v) > limit:
        return v[:limit] + "..."
    return v

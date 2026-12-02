"""Turn a `verify` report into an in-toto Statement about the release file.

The Statement is NOT signed. It is the payload a rebuilder would sign (for example
with Sigstore, inside a DSSE envelope) once a public service runs rebild; until then
it is a machine-readable record that anyone can recompute. The predicate is described
in docs/attestation-v0.1.md.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import List, Optional

from . import __version__

STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
PREDICATE_TYPE = "https://github.com/Lavder-Enterprise/rebild/blob/main/docs/attestation-v0.1.md"
VERIFIER = "https://github.com/Lavder-Enterprise/rebild"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _toolchain_matches(report: dict) -> Optional[bool]:
    """True when the rebuild used the toolchain of the release, False when not, None when unknown."""
    build = report.get("build") or {}
    checks = build.get("toolchain_checks") or []
    if checks and not all(c.get("ok") for c in checks):
        return False
    want = (report.get("release") or {}).get("toolchain") or {}
    have = build.get("toolchain") or {}
    keys = [k for k in ("DTXcodeBuild", "DTSDKBuild") if want.get(k) and have.get(k)]
    if keys:
        return all(want[k] == have[k] for k in keys)
    return True if checks else None


def statement(report: dict, release_file: Optional[str] = None, source_uri: Optional[str] = None) -> dict:
    """An unsigned in-toto Statement v1: the release file is the subject, the verify result the predicate."""
    if report.get("command") != "verify":
        raise SystemExit("rebild: attest needs a report written by `rebild verify`")
    release = report.get("release") or {}
    given = release.get("input") or {}
    digest, name = given.get("sha256"), Path(given.get("path") or "release").name
    if release_file:
        p = Path(release_file).expanduser()
        if not p.is_file():
            raise SystemExit(f"rebild: {p} is not a file; the subject of an attestation is the release file (.zip or .dmg)")
        actual = sha256_file(p)
        if digest and digest != actual:
            raise SystemExit(f"rebild: {p.name} has SHA-256 {actual}, the report was made from a file with {digest}")
        digest, name = actual, p.name
    if not digest:
        raise SystemExit("rebild: the report does not carry the SHA-256 of the release file; pass --release FILE")

    build = report.get("build") or {}
    cmp = report.get("compare") or {}
    summary = cmp.get("summary") or {}
    sig = release.get("signature") or {}
    pages = (cmp.get("signed_pages") or {}).get(cmp.get("labels", ["release"])[0]) or {}
    recipe: dict = {}
    if build.get("commands"):
        recipe = {"commands": build["commands"], "env": build.get("env") or {}}
    elif build.get("scheme"):
        recipe = {"xcodebuild": {"scheme": build["scheme"], "configuration": build.get("configuration"), "action": build.get("action") or "archive"}}
    pinned = build.get("packages_before") or {}
    predicate = {
        "verifier": {"id": VERIFIER, "version": __version__},
        "signed": False,
        "verdict": report.get("verdict"),
        "app": {
            "name": release.get("name"),
            "bundleId": release.get("bundle_id"),
            "version": release.get("version"),
            "build": release.get("build"),
            "architectures": release.get("archs") or [],
            "cdhash": release.get("cdhash") or {},
        },
        "release": {
            "signedBy": (sig.get("authority") or [None])[0],
            "teamId": sig.get("team"),
            "gatekeeper": release.get("gatekeeper") or {},
            "toolchain": {k: v for k, v in (release.get("toolchain") or {}).items() if k in ("DTXcodeBuild", "DTSDKBuild", "BuildMachineOSBuild")},
            "built": release.get("built"),
        },
        "source": {"uri": source_uri, "commit": build.get("source_commit")},
        "rebuild": {
            "started": build.get("started"),
            "seconds": build.get("seconds"),
            "recipe": recipe,
            "toolchain": build.get("toolchain") or {},
            "toolchainMatches": _toolchain_matches(report),
            "sourceRootLength": len(build.get("source_root") or "") or None,
            "packages": [{"identity": p.get("identity"), "version": p.get("version"), "revision": p.get("revision")} for p in build.get("packages") or []],
            "packagesPinned": build.get("packages_pinned"),
            "packagesBefore": pinned.get("before"),
            "attempts": len(report.get("attempts") or []) + 1,
        },
        "comparison": None,
        "warnings": report.get("warnings") or [],
    }
    if cmp:
        predicate["comparison"] = {
            "files": summary.get("files"),
            "identical": summary.get("identical"),
            "different": summary.get("different"),
            "onlyInRelease": summary.get("only_a"),
            "onlyInRebuild": summary.get("only_b"),
            "machOFiles": summary.get("macho_files"),
            "machODifferent": summary.get("macho_different"),
            "byCategory": summary.get("by_category") or {},
            "causes": [c.get("id") for c in cmp.get("causes") or []],
            "signedPages": {"matching": pages.get("other_pages_matching"), "total": pages.get("other_pages")} if pages else None,
        }
    return {
        "_type": STATEMENT_TYPE,
        "subject": [{"name": name, "digest": {"sha256": digest}}],
        "predicateType": PREDICATE_TYPE,
        "predicate": predicate,
    }


def statement_md(s: dict) -> List[str]:
    p = s["predicate"]
    sub = s["subject"][0]
    c = p.get("comparison") or {}
    out = [
        f"# rebild attest: {p['app'].get('name')} {p['app'].get('version')}",
        "",
        "**Not signed.** This is the statement a rebuilder would sign; as it is, it proves nothing about who wrote it.",
        "",
        f"- Subject: `{sub['name']}`, SHA-256 `{sub['digest']['sha256']}`",
        f"- Verdict: **{p.get('verdict')}**",
        f"- Source commit: `{p['source'].get('commit')}`" + (f" of {p['source']['uri']}" if p["source"].get("uri") else ""),
        f"- Toolchain of the rebuild matches the release: {({True: 'yes', False: 'no', None: 'unknown'})[p['rebuild'].get('toolchainMatches')]}",
    ]
    if c:
        out.append(f"- Files: {c.get('different')} of {c.get('files')} differ; Mach-O: {c.get('machODifferent')} of {c.get('machOFiles')}; causes: {', '.join(c.get('causes') or []) or 'none'}")
    out += ["", f"Statement type `{s['_type']}`, predicate type `{s['predicateType']}`."]
    return out

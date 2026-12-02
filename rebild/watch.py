"""Watch a list of apps for new releases: the first piece of a public rebuild service.

A watchlist names apps by GitHub repository, release file and build instructions:

  {"apps": [
    {"name": "coteditor", "repo": "coteditor/CotEditor", "asset": "CotEditor_*.dmg", "scheme": "CotEditor-Sparkle"},
    {"name": "pareto", "repo": "ParetoSecurity/pareto-mac", "asset": "ParetoSecurity.dmg", "recipe": "recipes/pareto.json"},
    {"name": "jan", "repo": "janhq/jan", "asset": "Jan_*_universal.dmg"}
  ]}

By default `watch` only asks GitHub for the latest release of each app and says which
ones are new. With fetch=True it downloads each new release and its source at the tag,
runs `changes` against the previous release it has, runs `verify --auto` when the entry
has a scheme or a recipe, writes an unsigned attestation, and remembers what it did.
Either way it writes a status page: index.md and index.json in the state directory.

Everything that touches the network goes through a Fetcher, so tests inject their own.
"""

from __future__ import annotations

import contextlib
import fnmatch
import io
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Callable, List, Optional

from . import attest, changes, report

REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
APP_KEYS = {"name", "repo", "asset", "scheme", "recipe", "project", "workspace", "configuration", "submodules", "notes"}


class Fetcher:
    """GitHub over HTTPS and git. Replace it in tests."""

    api = "https://api.github.com"

    def latest_release(self, repo: str) -> dict:
        """The latest published release of a repository, as the GitHub API returns it."""
        from urllib.request import Request, urlopen

        headers = {"User-Agent": "rebild", "Accept": "application/vnd.github+json"}
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token and shutil.which("gh"):
            # The GitHub CLI, when it is installed and signed in, is not held to the 60 requests
            # an hour of the anonymous API. rebild never sees its token.
            r = subprocess.run(["gh", "api", f"repos/{repo}/releases/latest"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if r.returncode == 0:
                return json.loads(r.stdout)
        if token:
            headers["Authorization"] = f"Bearer {token}"
        with urlopen(Request(f"{self.api}/repos/{repo}/releases/latest", headers=headers), timeout=30) as r:
            return json.loads(r.read())

    def download(self, url: str, dest: Path) -> None:
        from urllib.request import Request, urlopen

        if not url.startswith("https://github.com/"):
            raise RuntimeError(f"refusing to download from {url[:80]!r}: not a GitHub release URL")
        with urlopen(Request(url, headers={"User-Agent": "rebild"}), timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)

    def clone(self, repo: str, tag: str, dest: Path, submodules: bool = False) -> None:
        cmd = ["git", "-c", "advice.detachedHead=false", "clone", "-q", "--depth", "1", "--branch", tag]
        if submodules:
            cmd += ["--recurse-submodules", "--shallow-submodules"]
        r = subprocess.run(cmd + [f"https://github.com/{repo}.git", str(dest)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if r.returncode:
            raise RuntimeError(f"git clone failed: {r.stderr.strip()[:300]}")


def load_watchlist(path: str) -> List[dict]:
    p = Path(path).expanduser()
    try:
        data = json.loads(p.read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"rebild: cannot read watchlist {p}: {e}")
    apps = data.get("apps") if isinstance(data, dict) else None
    if not isinstance(apps, list) or not apps:
        raise SystemExit(f"rebild: watchlist {p} needs a list \"apps\"")
    seen = set()
    for a in apps:
        for key in ("name", "repo", "asset"):
            if not a.get(key):
                raise SystemExit(f"rebild: watchlist {p}: every app needs \"name\", \"repo\" and \"asset\"")
        unknown = set(a) - APP_KEYS
        if unknown:
            raise SystemExit(f"rebild: watchlist {p}: {a['name']} has unknown keys: {', '.join(sorted(unknown))}")
        if not REPO_RE.match(a["repo"]):
            raise SystemExit(f"rebild: watchlist {p}: {a['name']}: \"repo\" must be OWNER/NAME on GitHub")
        if a["name"] in seen or "/" in a["name"] or a["name"].startswith("."):
            raise SystemExit(f"rebild: watchlist {p}: app names must be unique and usable as folder names ({a['name']!r})")
        seen.add(a["name"])
        if a.get("recipe"):
            a["recipe"] = str((p.parent / a["recipe"]).resolve())
    return apps


def pick_asset(release: dict, pattern: str) -> dict:
    """The one release file whose name matches the pattern."""
    hits = [x for x in release.get("assets") or [] if fnmatch.fnmatchcase(x.get("name", ""), pattern)]
    if len(hits) != 1:
        names = ", ".join(x.get("name", "") for x in release.get("assets") or []) or "none"
        raise RuntimeError(f"{len(hits)} release files match {pattern!r} (files: {names})")
    a = hits[0]
    tag = str(release.get("tag_name") or "")
    # Both names come from the network and end up in file paths and in a git command line.
    if not tag or tag.startswith("-") or a["name"] != Path(a["name"]).name or a["name"].startswith("."):
        raise RuntimeError(f"unusable tag or file name: {tag!r}, {a['name']!r}")
    digest = a.get("digest") or ""
    return {
        "tag": tag,
        "published": release.get("published_at"),
        "asset": a["name"],
        "size": a.get("size"),
        "sha256": digest.split(":", 1)[1] if digest.startswith("sha256:") else None,
        "url": a.get("browser_download_url"),
    }


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _process(app: dict, latest: dict, entry: dict, state_dir: Path, fetcher: Fetcher, run: Callable[[List[str]], int], workdir: Optional[str]) -> dict:
    """Download one release and its source, compare it with the previous one, rebuild and verify it."""
    safe_tag = re.sub(r"[^A-Za-z0-9._+-]", "_", latest["tag"]).lstrip(".") or "_"
    base = state_dir / app["name"] / safe_tag
    if base.exists():
        shutil.rmtree(base)
    (base / "release").mkdir(parents=True)  # a new, empty folder for every download
    release_file = base / "release" / Path(latest["asset"]).name
    fetcher.download(latest["url"], release_file)
    digest = attest.sha256_file(release_file)
    done = {"tag": latest["tag"], "published": latest["published"], "asset": latest["asset"], "sha256": digest, "when": _now(),
            "dir": str(base.relative_to(state_dir)), "verdict": None, "changes_notable": None, "previous_tag": None, "notes": []}
    if latest.get("sha256") and latest["sha256"] != digest:
        raise RuntimeError(f"the downloaded file has SHA-256 {digest}, GitHub lists {latest['sha256']}")

    previous = entry.get("processed") or {}
    old_file = state_dir / previous["dir"] / "release" / previous["asset"] if previous.get("dir") else None
    if old_file and old_file.is_file() and previous.get("tag") != latest["tag"]:
        data = report.redact(changes.changes(str(old_file), str(release_file)))
        report.write(str(base / "changes"), "changes", data, [report.redact(line) for line in changes.changes_md(data)])
        done["changes_notable"] = data["notable"]
        done["previous_tag"] = previous["tag"]
    else:
        done["notes"].append("no earlier release in the state folder: nothing to compare with")

    if app.get("scheme") or app.get("recipe"):
        src = base / "src"
        fetcher.clone(app["repo"], latest["tag"], src, bool(app.get("submodules")))
        argv = ["verify", str(release_file), str(src), "--auto", "--out", str(base / "verify")]
        for key in ("scheme", "recipe", "project", "workspace", "configuration"):
            if app.get(key):
                argv += [f"--{key}", app[key]]
        if workdir:
            argv += ["--workdir", workdir]
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                run(argv)
            except SystemExit as e:
                done["notes"].append(f"verify stopped: {e}")
        # The reports and one rebuilt copy stay; the source can be cloned again.
        shutil.rmtree(src, ignore_errors=True)
        try:
            verify = json.loads((base / "verify" / "verify.json").read_text())
            done["verdict"] = verify.get("verdict")
            st = attest.statement(verify, str(release_file), f"git+https://github.com/{app['repo']}@{latest['tag']}")
            report.write(str(base), "attestation", st, attest.statement_md(st))
        except (OSError, ValueError):
            done["verdict"] = "error"
    else:
        done["notes"].append("no scheme or recipe in the watchlist: not rebuilt")
    return done


def watch(watchlist: str, state: Optional[str] = None, fetch: bool = False, only: Optional[str] = None,
          fetcher: Optional[Fetcher] = None, run: Optional[Callable[[List[str]], int]] = None, workdir: Optional[str] = None) -> dict:
    apps = load_watchlist(watchlist)
    state_dir = Path(state).expanduser() if state else Path(watchlist).expanduser().resolve().parent / "watch-state"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / "state.json"
    try:
        saved = json.loads(state_file.read_text()).get("apps", {})
    except (OSError, ValueError):
        saved = {}
    fetcher = fetcher or Fetcher()
    rows = []
    for app in apps:
        entry = saved.setdefault(app["name"], {})
        entry["repo"] = app["repo"]
        if only and app["name"] != only:
            rows.append(dict(entry, name=app["name"], status=entry.get("status") or "not checked"))
            continue
        entry["checked"] = _now()
        entry["error"] = None
        try:
            latest = pick_asset(fetcher.latest_release(app["repo"]), app["asset"])
            entry["latest"] = latest
            processed = entry.get("processed") or {}
            if processed.get("tag") == latest["tag"]:
                entry["status"] = "processed"
            elif fetch:
                done = _process(app, latest, entry, state_dir, fetcher, run, workdir)
                entry.setdefault("history", []).append({k: done[k] for k in ("tag", "sha256", "verdict", "changes_notable", "when")})
                entry["processed"] = done
                entry["status"] = "processed"
            else:
                entry["status"] = "new"
        except Exception as e:  # one app that fails must not stop the others
            entry["status"] = "error"
            entry["error"] = str(e)[:300]
        rows.append(dict(entry, name=app["name"]))
        # Saved after every app: a long run that stops keeps what it did.
        state_file.write_text(json.dumps({"apps": saved}, indent=2) + "\n")
    data = {"tool": "rebild", "command": "watch", "generated": _now(), "fetch": fetch, "apps": rows}
    report.write(str(state_dir), "index", data, watch_md(data))
    data["state"] = str(state_dir)
    return data


def watch_md(data: dict) -> List[str]:
    out = [
        "# rebild watch",
        "",
        f"Generated {data['generated']}. " + ("New releases were downloaded, compared and rebuilt." if data["fetch"] else "Releases were only looked up, nothing was downloaded."),
        "",
        "| App | Repository | Latest release | Published | File | Status | Changes worth reading | Rebuild verdict |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for a in data["apps"]:
        latest, done = a.get("latest") or {}, a.get("processed") or {}
        same = done.get("tag") == latest.get("tag")
        status = a.get("status") or ""
        if status == "error":
            status = f"error: {a.get('error')}"
        elif status == "new":
            status = "new, not fetched" + (f" (last processed: {done['tag']})" if done.get("tag") else "")
        notable = done.get("changes_notable") if same else None
        cells = [
            a["name"], a.get("repo") or "", latest.get("tag") or "", (latest.get("published") or "")[:10], latest.get("asset") or "", status,
            "" if notable is None else f"{notable} (since {done.get('previous_tag')})",
            (done.get("verdict") or "not rebuilt") if same else "",
        ]
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |")
    out += [
        "",
        "Status: «new» means GitHub lists a release that was not processed here; «processed» means it was",
        "downloaded, compared with the previous one and, when the watchlist says how to build it, rebuilt.",
        "The reports of each processed release are in `<app>/<tag>/` next to this file. Attestations are not signed.",
    ]
    return out

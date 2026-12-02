"""What changed between two versions of an app as distributed. Facts only, no judgment.

Each item says what was added, removed or changed. Items marked notable are the ones a person
responsible for the computers should read: who signs the app, what it is allowed to do, what
it installs to run in the background, which hosts it names, which AI components it carries.
"""

from __future__ import annotations

from typing import Dict, List

from . import profile as prof

SECTIONS = [
    ("signer", "Who signs it"),
    ("permissions", "What it is allowed to do"),
    ("helpers", "What it installs to run in the background"),
    ("network", "Hosts it names"),
    ("ai", "AI components"),
    ("components", "Bundled components and system frameworks"),
    ("build", "Version and build"),
    ("files", "Files"),
]


FILE_NAMES = 40  # added or removed file names listed in full


def _item(section: str, kind: str, what: str, detail: str = "", notable: bool = False) -> dict:
    return {"section": section, "kind": kind, "what": what, "detail": detail, "notable": notable}


def _set_diff(items: List[dict], section: str, label: str, old, new, notable: bool = True, meaning=None) -> None:
    old, new = set(old), set(new)
    for x in sorted(new - old):
        items.append(_item(section, "added", f"{label}: {x}", (meaning or {}).get(x, ""), notable))
    for x in sorted(old - new):
        items.append(_item(section, "removed", f"{label}: {x}", (meaning or {}).get(x, ""), notable))


def _short(v) -> str:
    s = str(v)
    return s if len(s) <= 100 else s[:100] + "..."


def diff(old: dict, new: dict, file_comparison: dict = None) -> List[dict]:
    items: List[dict] = []

    # Who signs it.
    so, sn = old["signature"], new["signature"]
    if so.get("team") != sn.get("team"):
        items.append(_item("signer", "changed", "signing team", f"{so.get('team')} -> {sn.get('team')}", True))
    if so.get("authority") != sn.get("authority"):
        items.append(_item("signer", "changed", "signing certificate", f"{so.get('authority')} -> {sn.get('authority')}", True))
    if so.get("flags") != sn.get("flags"):
        items.append(_item("signer", "changed", "signature flags (hardened runtime)", f"{so.get('flags')} -> {sn.get('flags')}", True))
    if so.get("notarization_ticket") != sn.get("notarization_ticket"):
        items.append(_item("signer", "changed", "stapled notarization ticket", f"{so.get('notarization_ticket')} -> {sn.get('notarization_ticket')}", True))
    if so.get("gatekeeper") != sn.get("gatekeeper"):
        items.append(_item("signer", "changed", "Gatekeeper checks", f"{so.get('gatekeeper')} -> {sn.get('gatekeeper')}", True))
    if old.get("bundle_id") != new.get("bundle_id"):
        items.append(_item("signer", "changed", "bundle identifier", f"{old.get('bundle_id')} -> {new.get('bundle_id')}", True))

    # What it is allowed to do.
    eo, en = old["entitlements"], new["entitlements"]
    for exe in sorted(set(eo) | set(en)):
        a, b = eo.get(exe, {}), en.get(exe, {})
        for key in sorted(set(a) | set(b)):
            meaning = prof.ENTITLEMENTS.get(key, "")
            if key not in a:
                items.append(_item("permissions", "added", f"entitlement {key} = {_short(b[key])}", f"{exe}; {meaning}".rstrip("; "), True))
            elif key not in b:
                items.append(_item("permissions", "removed", f"entitlement {key}", f"{exe}; {meaning}".rstrip("; "), True))
            elif a[key] != b[key]:
                items.append(_item("permissions", "changed", f"entitlement {key}", f"{exe}; {_short(a[key])} -> {_short(b[key])}", True))
    uo, un = old["usage_descriptions"], new["usage_descriptions"]
    for key in sorted(set(uo) | set(un)):
        what = prof.USAGE.get(key, key)
        if key not in uo:
            items.append(_item("permissions", "added", f"asks for {what} ({key})", _short(un[key]), True))
        elif key not in un:
            items.append(_item("permissions", "removed", f"no longer asks for {what} ({key})", "", True))
        elif uo[key] != un[key]:
            items.append(_item("permissions", "changed", f"text shown when asking for {what}", f"{_short(uo[key])} -> {_short(un[key])}", False))
    _set_diff(items, "permissions", "URL scheme", old["url_schemes"], new["url_schemes"])
    if old["transport_security"] != new["transport_security"]:
        items.append(_item("permissions", "changed", "App Transport Security exceptions", f"{old['transport_security']} -> {new['transport_security']}", True))

    # What it installs to run in the background.
    ho, hn = old["helpers"], new["helpers"]
    for key, label in (
        ("launch_agents", "launch agent"),
        ("launch_daemons", "launch daemon"),
    ):
        _set_diff(items, "helpers", label, [j["file"] for j in ho[key]], [j["file"] for j in hn[key]])
        jobs_old = {j["file"]: j for j in ho[key]}
        for j in hn[key]:
            if j["file"] in jobs_old and jobs_old[j["file"]] != j:
                items.append(_item("helpers", "changed", f"{label}: {j['file']}", f"{jobs_old[j['file']]} -> {j}", True))
    for key, label in (
        ("login_items", "login item"),
        ("privileged_helpers", "privileged helper"),
        ("system_extensions", "system extension"),
        ("xpc_services", "XPC service"),
    ):
        _set_diff(items, "helpers", label, ho[key], hn[key])
    _set_diff(
        items,
        "helpers",
        "app extension",
        [f"{e['path']} ({e['point']})" for e in ho["app_extensions"]],
        [f"{e['path']} ({e['point']})" for e in hn["app_extensions"]],
    )
    if ho["background_only"] != hn["background_only"]:
        items.append(_item("helpers", "changed", "runs without a Dock icon", f"{ho['background_only']} -> {hn['background_only']}", True))

    # Hosts it names.
    if old.get("update_feed") != new.get("update_feed"):
        items.append(_item("network", "changed", "update feed", f"{old.get('update_feed')} -> {new.get('update_feed')}", True))
    _set_diff(items, "network", "host", old["hosts"], new["hosts"])

    # AI components.
    ao, an = old["ai"], new["ai"]
    mo = {m["path"]: m for m in ao["models"]}
    mn = {m["path"]: m for m in an["models"]}
    for path in sorted(set(mo) | set(mn)):
        if path not in mo:
            items.append(_item("ai", "added", f"model file {path}", f"{mn[path]['format']}, {mn[path]['bytes']} bytes", True))
        elif path not in mn:
            items.append(_item("ai", "removed", f"model file {path}", mo[path]["format"], True))
        elif (mo[path].get("sha256"), mo[path]["bytes"]) != (mn[path].get("sha256"), mn[path]["bytes"]):
            items.append(_item("ai", "changed", f"model file {path}", f"{mo[path]['bytes']} -> {mn[path]['bytes']} bytes, different content", True))
    _set_diff(items, "ai", "on-device ML framework", ao["frameworks"], an["frameworks"])
    _set_diff(items, "ai", "ML library", ao["libraries"], an["libraries"])
    _set_diff(
        items,
        "ai",
        "names the AI service",
        [f"{k} ({v['provider']})" for k, v in ao["services"].items()],
        [f"{k} ({v['provider']})" for k, v in an["services"].items()],
    )
    _set_diff(items, "ai", "tokenizer file", ao["tokenizers"], an["tokenizers"])

    # Bundled components and system frameworks.
    co = {c["path"]: c for c in old["components"]}
    cn = {c["path"]: c for c in new["components"]}
    _set_diff(items, "components", "bundle", co, cn)
    for path in sorted(set(co) & set(cn)):
        if co[path].get("version") != cn[path].get("version"):
            items.append(_item("components", "changed", f"bundle {path}", f"version {co[path].get('version')} -> {cn[path].get('version')}", False))
    lo, ln = old["linked"], new["linked"]
    _set_diff(items, "components", "private system framework", lo["private_frameworks"], ln["private_frameworks"])
    for fw in sorted(set(ln["system_frameworks"]) - set(lo["system_frameworks"])):
        items.append(_item("components", "added", f"system framework: {fw}", prof.SENSITIVE_FRAMEWORKS.get(fw, ""), fw in prof.SENSITIVE_FRAMEWORKS))
    for fw in sorted(set(lo["system_frameworks"]) - set(ln["system_frameworks"])):
        items.append(_item("components", "removed", f"system framework: {fw}", prof.SENSITIVE_FRAMEWORKS.get(fw, ""), False))
    _set_diff(items, "components", "embedded library", lo["embedded"], ln["embedded"], notable=False)

    # Version and build.
    for key, label in (("version", "version"), ("build", "build number"), ("minimum_os", "minimum macOS")):
        if old.get(key) != new.get(key):
            items.append(_item("build", "changed", label, f"{old.get(key)} -> {new.get(key)}"))
    if old.get("archs") != new.get("archs"):
        items.append(_item("build", "changed", "architectures", f"{' '.join(old.get('archs', []))} -> {' '.join(new.get('archs', []))}", True))
    to, tn = old.get("toolchain", {}), new.get("toolchain", {})
    if to.get("DTXcodeBuild") != tn.get("DTXcodeBuild"):
        items.append(_item("build", "changed", "Xcode build", f"{to.get('DTXcodeBuild')} -> {tn.get('DTXcodeBuild')}"))

    # Files, compared after removing the signatures from both copies.
    if file_comparison:
        fs = file_comparison["summary"]
        items.append(
            _item(
                "files",
                "changed",
                f"{fs['only_b']} files added, {fs['only_a']} removed, {fs['different']} changed, {fs['identical']} the same once signatures are removed",
                f"size {old['files']['bytes']} -> {new['files']['bytes']} bytes",
            )
        )
        for kind, key in (("added", "added"), ("removed", "removed")):
            names = file_comparison.get(key) or []
            if names:
                more = f" and {len(names) - FILE_NAMES} more" if len(names) > FILE_NAMES else ""
                items.append(_item("files", kind, f"files {kind}", ", ".join(names[:FILE_NAMES]) + more))
        same = []
        for c in file_comparison["components"]:
            if c["verdict"] == "identical":
                if c["component"] != "(app)":
                    same.append(c["component"])
                continue
            items.append(
                _item(
                    "files",
                    "changed",
                    c["component"],
                    f"{c['different']} of {c['files']} files changed, {c['only_b']} added, {c['only_a']} removed",
                )
            )
        if same:
            items.append(_item("files", "same", "unchanged components", ", ".join(same)))
    return items


def changes(old_path: str, new_path: str) -> dict:
    from . import compare

    old, new = prof.profile(old_path), prof.profile(new_path)
    cmp = compare.compare(old_path, new_path, labels=("old", "new"))
    file_comparison = {"summary": cmp["summary"], "components": cmp["components"], "added": cmp["only_b"], "removed": cmp["only_a"]}
    items = diff(old, new, file_comparison)
    notable = [i for i in items if i["notable"]]
    unchanged = [title for key, title in SECTIONS[:5] if not any(i["section"] == key for i in items)]

    return {
        "tool": "rebild",
        "command": "changes",
        "old": old,
        "new": new,
        "notable": len(notable),
        "unchanged_sections": unchanged,
        "file_comparison": file_comparison,
        "items": items,
    }


def _table(header: List[str], rows: List[List]) -> List[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    return out


def changes_md(r: dict) -> List[str]:
    old, new = r["old"], r["new"]
    out = [f"# rebild changes: {new['name']} {old.get('version')} ({old.get('build')}) to {new.get('version')} ({new.get('build')})", ""]
    out += _table(
        ["", "Old", "New"],
        [
            ["Input", old["input"]["path"], new["input"]["path"]],
            ["SHA-256 of the file", old["input"].get("sha256", "-"), new["input"].get("sha256", "-")],
            ["Signed by", old["signature"].get("authority"), new["signature"].get("authority")],
            ["Gatekeeper", " / ".join(old["signature"].get("gatekeeper", {}).values()), " / ".join(new["signature"].get("gatekeeper", {}).values())],
            ["Files", old["files"]["count"], new["files"]["count"]],
        ],
    ) + [""]
    notable = [i for i in r["items"] if i["notable"]]
    out += ["## Worth reading", ""]
    if notable:
        out += _table(["", "Change", "Detail"], [[i["kind"], i["what"], i["detail"]] for i in notable]) + [""]
    else:
        out += ["Nothing changed in who signs the app, what it is allowed to do, what it installs, the hosts it names or its AI components.", ""]
    if r["unchanged_sections"] and notable:
        out += ["No change in: " + "; ".join(s.lower() for s in r["unchanged_sections"]) + ".", ""]
    for key, title in SECTIONS:
        rows = [i for i in r["items"] if i["section"] == key and not i["notable"]]
        if rows:
            out += [f"## {title}: other changes", ""] + _table(["", "Change", "Detail"], [[i["kind"], i["what"], i["detail"]] for i in rows]) + [""]
    out += [
        "## What this report is",
        "",
        "A list of facts read from the two files as distributed: signatures, declared permissions, bundled code, "
        "and names found in the files. It does not run the app, it cannot see names that are built at run time or "
        "hidden, and it does not say whether a change is good or bad.",
        "",
    ]
    return out


def profile_md(p: dict) -> List[str]:
    """The sections that `inspect` adds: permissions, helpers, hosts, AI components."""
    out = ["## What it is allowed to do", ""]
    rows = []
    for exe, ents in p["entitlements"].items():
        for k, v in ents.items():
            rows.append([exe, k, _short(v), prof.ENTITLEMENTS.get(k, "")])
    out += (_table(["Executable", "Entitlement", "Value", "Meaning"], rows) if rows else ["No entitlements."]) + [""]
    if p["usage_descriptions"]:
        out += _table(["Asks for", "Key", "Text shown to the user"], [[prof.USAGE.get(k, "?"), k, v] for k, v in p["usage_descriptions"].items()]) + [""]
    h = p["helpers"]
    rows = (
        [["launch agent", j["file"], j["program"]] for j in h["launch_agents"]]
        + [["launch daemon", j["file"], j["program"]] for j in h["launch_daemons"]]
        + [["login item", x, ""] for x in h["login_items"]]
        + [["privileged helper", x, ""] for x in h["privileged_helpers"]]
        + [["system extension", x, ""] for x in h["system_extensions"]]
        + [["app extension", e["path"], e["point"]] for e in h["app_extensions"]]
        + [["XPC service", x, ""] for x in h["xpc_services"]]
    )
    out += ["## What it installs to run in the background", ""] + (_table(["Kind", "Name", "Detail"], rows) if rows else ["Nothing."]) + [""]
    sens = [f"{f} ({prof.SENSITIVE_FRAMEWORKS[f]})" for f in p["linked"]["system_frameworks"] if f in prof.SENSITIVE_FRAMEWORKS]
    out += ["## System frameworks", "", f"{len(p['linked']['system_frameworks'])} public, {len(p['linked']['private_frameworks'])} private."]
    if sens:
        out += ["Among them: " + ", ".join(sens) + "."]
    if p["linked"]["private_frameworks"]:
        out += ["Private: " + ", ".join(p["linked"]["private_frameworks"]) + "."]
    out += ["", "## Hosts it names", ""]
    if p.get("update_feed"):
        out += [f"Update feed: {p['update_feed']}", ""]
    out += [", ".join(f"{h_} ({n})" for h_, n in p["hosts"].items()) or "None found.", ""]
    out += ["The number is how many files contain the name. A name in a file is not proof that the app connects to it.", ""]
    ai = p["ai"]
    out += ["## AI components", ""]
    if not (ai["models"] or ai["frameworks"] or ai["libraries"] or ai["services"] or ai["tokenizers"]):
        out += ["No model files, on-device ML frameworks, ML libraries or AI service names found.", ""]
    else:
        if ai["models"]:
            rows = []
            for m in ai["models"]:
                meta = "; ".join(f"{k}={v}" for k, v in list((m.get("metadata") or {}).items())[:5])
                pub = m.get("published_as")
                rows.append([m["path"], m["format"], m["bytes"], m.get("sha256", "")[:16], meta, pub if pub else ("not found in the given repositories" if "published_as" in m else "")])
            out += _table(["Model file", "Format", "Bytes", "SHA-256 (first 16)", "Metadata", "Published as"], rows) + [""]
        if ai["frameworks"]:
            out += ["On-device ML frameworks: " + ", ".join(ai["frameworks"]) + ".", ""]
        if ai["libraries"]:
            out += ["ML libraries: " + ", ".join(ai["libraries"]) + ".", ""]
        if ai["tokenizers"]:
            out += ["Tokenizer files: " + ", ".join(ai["tokenizers"][:10]) + ".", ""]
        if ai["services"]:
            out += _table(["Names the service", "Provider", "In files"], [[k, v["provider"], ", ".join(v["files"])] for k, v in ai["services"].items()]) + [""]
    return out

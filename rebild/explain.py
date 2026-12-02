"""Turn a rebild report into plain words, for the person who looks after the computers.

The text is generated from the report with fixed rules, so it says nothing the report does
not say. A language model can be asked to rewrite it (another language, a friendlier tone):
its text is added under a clear label, and the result never depends on it.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
from typing import List, Optional

from . import profile as prof

CATEGORY_WORDS = {
    "metadata": ("differs only in records of which Mac and which developer tools built it", "differ only in records of which Mac and which developer tools built them"),
    "build-path": ("differs only in the name of the folder where it was built", "differ only in the name of the folder where they were built"),
    "generated": ("differs only in values that Apple's tools generate anew on every build", "differ only in values that Apple's tools generate anew on every build"),
    "info": ("is a settings file with different values, such as a build number", "are settings files with different values, such as a build number"),
    "code": ("is a program file whose code differs", "are program files whose code differs"),
    "resource": ("is another kind of file (image, interface file, data) with different content", "are other files (images, interface files, data) with different content"),
    "structure": ("exists in only one of the two copies, or has different permissions", "exist in only one of the two copies, or have different permissions"),
}
LIMITS = [
    "This check compares the download with the public source code. It does not review the source code: "
    "if the source contains something harmful, the download contains it too.",
    "It ran on one computer. A second, independent rebuild would make the result stronger.",
]


def _n(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def _compare_lines(c: dict, a: str, b: str) -> List[str]:
    s = c["summary"]
    out = [
        f"- {_n(s['files'], 'file')} were compared, {s['macho_files']} of them program files, after removing Apple's "
        f"signatures from both copies. {s['identical']} are exactly the same."
    ]
    sp = (c.get("signed_pages") or {}).get(a)
    if sp and sp.get("other_pages"):
        out.append(
            f"- The signature on the {a} covers its program code page by page. {sp['other_pages_matching']} of "
            f"{sp['other_pages']} of those pages are the same in the {b}."
        )
    cats = dict(s["by_category"])
    if s["only_a"] or s["only_b"]:
        cats["structure"] = cats.get("structure", 0) + s["only_a"] + s["only_b"]
    for cat in ("code", "resource", "info", "structure", "build-path", "generated", "metadata"):
        if cats.get(cat):
            names = [f["path"].rsplit("/", 1)[-1] for f in c["files"] if f["category"] == cat][:4]
            words = CATEGORY_WORDS[cat][0 if cats[cat] == 1 else 1]
            out.append(f"- {_n(cats[cat], 'file')} {words}" + (f" ({', '.join(names)})." if cat in ("code", "resource", "info") else "."))
    return out


def _cause_lines(c: dict) -> List[str]:
    out = []
    for cause in c.get("causes", []):
        ev = cause.get("evidence") or {}
        if cause["id"] == "toolchain" and "DTXcodeBuild" in ev:
            out.append(f"- The two copies were built with different versions of Apple's developer tools (Xcode build {ev['DTXcodeBuild'][0]} and {ev['DTXcodeBuild'][1]}).")
        elif cause["id"] == "toolchain" and any(k.startswith("linked ") for k in ev):
            a, b = next(v for k, v in ev.items() if k.startswith("linked "))
            out.append(f"- The two copies were put together by different versions of Apple's linker and system libraries ({a}; {b}), even though the compiler named in the recipe is the same.")
        elif cause["id"] == "toolchain":
            out.append("- The two copies were built on different versions of macOS or of the developer tools.")
        elif cause["id"] == "scroll-bars":
            out.append("- An interface file differs in the layout of a scrolling area. Apple's interface compiler follows the «Show scroll bars» setting of the Mac it runs on, so this points to that setting, not to the source. It was not confirmed by changing the setting.")
        elif cause["id"] == "locale":
            out.append("- An interface file holds the decimal point and the thousands separator the other way round. Apple's interface compiler takes them from the region of the Mac it runs on, so this points to that setting, not to the source. It was not confirmed by changing the region.")
        elif cause["id"] == "path-length":
            out.append("- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.")
        elif cause["id"] == "build-path":
            out.append("- The two copies were built in different folders, and the folder names are written into the program files.")
        elif cause["id"] == "info-plist":
            out.append("- Some settings differ: " + ", ".join(list(ev)[:5]) + ".")
        elif cause["id"] == "files":
            out.append("- Some files exist in only one of the two copies.")
        elif cause["id"] == "icons":
            out.append("- The app icon was drawn again during the build and came out with slightly different pixels.")
        elif cause["id"] == "architectures":
            out.append("- The two copies were built for different processors.")
    return out


def _verify_headline(r: dict) -> str:
    c = r.get("compare")
    if not c:
        return "The app could not be rebuilt from its source code, so nothing could be compared."
    v = c["verdict"]
    cats = c["summary"]["by_category"]
    causes = {x["id"] for x in c.get("causes", [])}
    if v == "identical":
        return "The app you can download is exactly what its public source code produces."
    if v == "equivalent":
        return "No program code differs between the app you can download and a rebuild from its public source code. The two are equivalent, not identical: some bytes that are not code differ."
    if "toolchain" in causes and cats.get("code"):
        return "Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version."
    if "path-length" in causes:
        return "Not confirmed yet: the program code differs only because of the length of the build folder's name. Running the check again with --auto removes that difference."
    if not cats.get("code"):
        return "The program code matches the public source code. Some other files differ."
    return "The download and the rebuild differ in program code, and the check could not trace the difference to a harmless cause."


def explain_verify(r: dict) -> List[str]:
    rel = r["release"]
    out = [f"# In plain words: {rel['name']} {rel.get('version')}", "", f"**{_verify_headline(r)}**", ""]
    c = r.get("compare")
    out += ["## What was checked", ""]
    out.append(f"- The file as published ({rel['input']['path'].rsplit('/', 1)[-1]}) against a rebuild from the source code at commit {str(r['build'].get('source_commit'))[:12]}.")
    g = rel.get("gatekeeper") or {}
    if g:
        accepted = g.get("codesign_verify") == "valid" and str(g.get("spctl", "")).startswith("accepted")
        out.append(f"- macOS {'accepts' if accepted else 'does not accept'} the published app as it is: signature {g.get('codesign_verify')}, Gatekeeper {g.get('spctl')}, {g.get('stapler')}.")
    att = r.get("attestation")
    if att and att.get("verified"):
        out.append("- The publisher's build attestation is valid and names the same source commit." if not any("attestation" in w for w in r.get("warnings", [])) else "- The publisher's build attestation is valid, but it names another source commit.")
    if c:
        out += _compare_lines(c, "release", "rebuild")
        causes = _cause_lines(c)
        if causes:
            out += ["", "## Why they differ", ""] + causes
    out += ["", "## What this does not tell you", ""] + [f"- {x}" for x in LIMITS]
    if c and c["verdict"] == "equivalent":
        mb = c["summary"].get("macho_bytes") or {}
        counted = f" In the program files {mb['total']} bytes differ, {mb['other']} of them outside the build records and the folder names." if mb else ""
        out.append("- The two copies are not identical file for file, so their checksums differ. The differences are the bookkeeping listed above." + counted)
    return out


def explain_compare(r: dict) -> List[str]:
    a, b = r["labels"]
    head = {
        "identical": "The two copies are exactly the same once Apple's signatures are removed.",
        "equivalent": "No program code differs between the two copies.",
        "different": "The two copies differ.",
    }[r["verdict"]]
    out = [f"# In plain words: {a} and {b}", "", f"**{head}**", "", "## What was checked", ""] + _compare_lines(r, a, b)
    causes = _cause_lines(r)
    if causes:
        out += ["", "## Why they differ", ""] + causes
    return out


def explain_twice(r: dict) -> List[str]:
    out = [f"# In plain words: building {r.get('scheme') or 'the app'} more than once", ""]
    same = r["pairs"].get("same path (run 1 vs run 2)")
    other = r["pairs"].get("other path (run 1 vs run 3)")
    words = {"identical": "exactly the same app", "equivalent": "the same program code, though not the same files byte for byte", "different": "a different result"}
    if same:
        out.append(f"**Building the same source twice in the same folder gives {words[same['verdict']]}.**")
    if other:
        out.append(f"**Building it in another folder gives {words[other['verdict']]}.**")
    for name, c in r["pairs"].items():
        if c:
            out += ["", f"## {name}", ""] + _compare_lines(c, c["labels"][0], c["labels"][1]) + _cause_lines(c)
    out += ["", "A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained."]
    return out


def explain_changes(r: dict) -> List[str]:
    old, new = r["old"], r["new"]
    notable = [i for i in r["items"] if i["notable"]]
    out = [f"# In plain words: {new['name']} {old.get('version')} to {new.get('version')}", ""]
    if not notable:
        out += ["**This update changes nothing in who signs the app, what it is allowed to do, what it runs in the background, the hosts it names, or its AI components.**", ""]
    else:
        out += [f"**This update has {_n(len(notable), 'change')} worth reading.**", ""]
        verb = {"added": "New", "removed": "Gone", "changed": "Changed"}
        for i in notable:
            out.append(f"- {verb.get(i['kind'], i['kind'])}: {i['what']}" + (f" ({i['detail']})" if i["detail"] else ""))
        out.append("")
    fc = r.get("file_comparison")
    if fc:
        s = fc["summary"]
        out += [f"Of {_n(s['files'], 'file')}, {s['identical']} are the same in both versions once signatures are removed, {s['different']} changed, {s['only_b']} are new and {s['only_a']} are gone.", ""]
        same = [c["component"].rsplit("/", 1)[-1] for c in fc["components"] if c["verdict"] == "identical" and c["component"] != "(app)"]
        if same:
            out += ["Bundled components that did not change: " + ", ".join(same) + ".", ""]
    out += [
        "## What this does not tell you",
        "",
        "- Whether a change is good or bad. That is for a person to decide.",
        "- What the app does when it runs. The report reads what the files declare and contain.",
    ]
    return out


def explain_inspect(r: dict) -> List[str]:
    p = r.get("profile") or {}
    sig = r.get("signature", {})
    out = [f"# In plain words: {r['name']} {r.get('version')}", ""]
    if sig.get("signed"):
        out.append(f"- Signed by {(sig.get('authority') or ['an unknown signer'])[0]}. macOS says: {', '.join((r.get('gatekeeper') or {}).values())}.")
    else:
        out.append("- Not signed.")
    allowed = sorted({prof.ENTITLEMENTS[k] for e in (p.get("entitlements") or {}).values() for k, v in e.items() if k in prof.ENTITLEMENTS and v})
    if allowed:
        out.append("- It declares that it may: " + "; ".join(allowed) + ".")
    asks = sorted({prof.USAGE.get(k, k) for k in p.get("usage_descriptions") or {}})
    if asks:
        out.append("- It can ask the user for: " + ", ".join(asks) + ".")
    h = p.get("helpers") or {}
    bg = [label for key, label in (("login_items", "a login item"), ("launch_agents", "a launch agent"), ("launch_daemons", "a system-wide background job"), ("privileged_helpers", "a helper that runs with administrator rights"), ("system_extensions", "a system extension")) if h.get(key)]
    out.append("- It installs: " + ", ".join(bg) + "." if bg else "- It installs nothing that runs in the background.")
    ai = p.get("ai") or {}
    if ai.get("models") or ai.get("frameworks") or ai.get("libraries") or ai.get("services"):
        parts = []
        if ai.get("models"):
            parts.append(_n(len(ai["models"]), "model file"))
        if ai.get("frameworks") or ai.get("libraries"):
            parts.append("on-device machine learning (" + ", ".join(ai.get("frameworks", []) + ai.get("libraries", [])) + ")")
        if ai.get("services"):
            parts.append("the names of AI services (" + ", ".join(sorted({v["provider"] for v in ai["services"].values()})) + ")")
        out.append("- AI components: " + "; ".join(parts) + ".")
    else:
        out.append("- No AI components were found in its files.")
    out.append(f"- Its files name {_n(len(p.get('hosts') or {}), 'host')}.")
    out += ["", "These are facts read from the app's files. They do not say what the app does when it runs."]
    return out


EXPLAINERS = {
    "verify": explain_verify,
    "compare": explain_compare,
    "twice": explain_twice,
    "changes": explain_changes,
}

PROMPT = """You rewrite a technical verification report for a person who looks after a few Macs
in a small organization and is not a programmer. Write in {language}, in at most 180 words.

Rules:
- Use only the facts below. Add nothing, and do not guess causes.
- Keep the result exactly as stated in the first bold sentence. Do not make it sound better or worse.
- Do not call the app safe, unsafe, trustworthy or suspicious. The report does not judge.
- Keep every number as it is.
- Plain sentences, no headings, no lists longer than four items.

Report:
"""


def facts_for_model(r: dict) -> dict:
    """The part of a report a model gets: results and causes, without long file lists."""
    cmd = r.get("command")
    if cmd == "changes":
        return {"notable": [i for i in r["items"] if i["notable"]][:40], "unchanged_sections": r.get("unchanged_sections"), "files": (r.get("file_comparison") or {}).get("summary")}
    c = r.get("compare") if cmd == "verify" else r
    out = {"warnings": r.get("warnings"), "suggestion": r.get("suggestion")}
    if c and "summary" in c:
        out.update({"verdict": c["verdict"], "summary": c["summary"], "causes": [{"id": x["id"], "text": x["text"]} for x in c.get("causes", [])]})
    return out


def ask_model(command: str, text: str, facts: dict, language: str, timeout: int = 300) -> dict:
    prompt = PROMPT.format(language=language) + text + "\n\nFacts (JSON):\n" + json.dumps(facts, default=str)[:12000] + "\n"
    try:
        r = subprocess.run(shlex.split(command), input=prompt, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"command": command, "error": str(e)}
    if r.returncode:
        return {"command": command, "error": (r.stderr.strip() or f"exit code {r.returncode}")[:300]}
    answer = r.stdout.strip()
    known = set(re.findall(r"\d[\d.,]*\d|\d", prompt))
    unknown = sorted({n for n in re.findall(r"\d[\d.,]*\d|\d", answer) if n not in known and n.rstrip(".,") not in known})
    return {"command": command, "language": language, "text": answer, "numbers_not_in_report": unknown}


def explain(r: dict, llm_command: Optional[str] = None, language: str = "English") -> dict:
    fn = EXPLAINERS.get(r.get("command"), explain_inspect if "signature" in r else None)
    if fn is None:
        raise SystemExit("rebild: this file is not a rebild report (verify, compare, twice, changes or inspect JSON)")
    lines = fn(r)
    out = {"tool": "rebild", "command": "explain", "of": r.get("command") or "inspect", "text": "\n".join(lines), "model": None}
    if llm_command:
        out["model"] = ask_model(llm_command, out["text"], facts_for_model(r), language)
    return out


def explain_md(e: dict) -> List[str]:
    lines = e["text"].splitlines()
    m = e.get("model")
    if m:
        lines += ["", "## The same, rewritten by a language model", ""]
        if m.get("error"):
            lines += [f"The model command failed: {m['error']}"]
        else:
            lines += [
                f"_Written by a language model (`{m['command']}`), in {m['language']}. It can contain mistakes. "
                "The result above was computed without it._",
                "",
                m["text"],
            ]
            if m["numbers_not_in_report"]:
                lines += ["", "Numbers in this text that are not in the report: " + ", ".join(m["numbers_not_in_report"]) + "."]
    return lines

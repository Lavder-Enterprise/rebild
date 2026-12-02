"""What an app declares and carries, read from the bundle as distributed. No source needed.

A profile lists facts: who signed the app, which entitlements and privacy permissions it
declares, which helpers it installs, which components and system frameworks it uses, which
host names appear in its files, and which machine-learning models and AI services it
carries or names. It does not run the app and does not judge it.
"""

from __future__ import annotations

import hashlib
import json
import os
import plistlib
import re
import struct
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from . import bundle, macho

# Plain-language meaning of the entitlements and privacy keys people should notice.
ENTITLEMENTS = {
    "com.apple.security.app-sandbox": "runs inside the App Sandbox",
    "com.apple.security.device.camera": "use the camera",
    "com.apple.security.device.audio-input": "use the microphone",
    "com.apple.security.device.microphone": "use the microphone",
    "com.apple.security.device.bluetooth": "use Bluetooth",
    "com.apple.security.device.usb": "talk to USB devices",
    "com.apple.security.personal-information.location": "read the location",
    "com.apple.security.personal-information.addressbook": "read the contacts",
    "com.apple.security.personal-information.calendars": "read the calendars",
    "com.apple.security.personal-information.photos-library": "read the photo library",
    "com.apple.security.automation.apple-events": "control other apps (Apple Events)",
    "com.apple.security.network.client": "open outgoing network connections",
    "com.apple.security.network.server": "accept incoming network connections",
    "com.apple.security.files.user-selected.read-only": "read files the user picks",
    "com.apple.security.files.user-selected.read-write": "read and write files the user picks",
    "com.apple.security.files.downloads.read-write": "read and write the Downloads folder",
    "com.apple.security.files.all": "read and write all files",
    "com.apple.security.cs.disable-library-validation": "load code signed by anyone",
    "com.apple.security.cs.allow-jit": "generate code at run time (JIT)",
    "com.apple.security.cs.allow-unsigned-executable-memory": "run unsigned code in memory",
    "com.apple.security.cs.allow-dyld-environment-variables": "let environment variables inject libraries",
    "com.apple.security.cs.disable-executable-page-protection": "turn off executable memory protection",
    "com.apple.security.cs.debugger": "debug other processes",
    "com.apple.security.get-task-allow": "let other processes debug it (development builds)",
    "com.apple.security.application-groups": "share data with the developer's other apps",
    "com.apple.developer.system-extension.install": "install system extensions",
    "com.apple.developer.networking.networkextension": "filter or tunnel network traffic",
    "com.apple.developer.endpoint-security.client": "watch system security events",
    "keychain-access-groups": "share keychain items",
}
USAGE = {
    "NSCameraUsageDescription": "camera",
    "NSMicrophoneUsageDescription": "microphone",
    "NSLocationUsageDescription": "location",
    "NSLocationWhenInUseUsageDescription": "location",
    "NSLocationAlwaysUsageDescription": "location",
    "NSContactsUsageDescription": "contacts",
    "NSCalendarsUsageDescription": "calendars",
    "NSCalendarsFullAccessUsageDescription": "calendars",
    "NSRemindersUsageDescription": "reminders",
    "NSPhotoLibraryUsageDescription": "photo library",
    "NSAppleEventsUsageDescription": "control of other apps",
    "NSBluetoothAlwaysUsageDescription": "Bluetooth",
    "NSLocalNetworkUsageDescription": "devices on the local network",
    "NSSpeechRecognitionUsageDescription": "speech recognition",
    "NSDesktopFolderUsageDescription": "the Desktop folder",
    "NSDocumentsFolderUsageDescription": "the Documents folder",
    "NSDownloadsFolderUsageDescription": "the Downloads folder",
    "NSSystemAdministrationUsageDescription": "system administration",
    "NSFaceIDUsageDescription": "Face ID",
    "NSScreenCaptureUsageDescription": "screen recording",
    "NSAudioCaptureUsageDescription": "audio from other apps",
}
# System frameworks that give access to something people care about.
SENSITIVE_FRAMEWORKS = {
    "AVFoundation": "camera, microphone and media",
    "AVFAudio": "audio input and output",
    "CoreLocation": "location",
    "Contacts": "contacts",
    "EventKit": "calendars and reminders",
    "Photos": "photo library",
    "ScreenCaptureKit": "screen recording",
    "CoreBluetooth": "Bluetooth",
    "NetworkExtension": "network filtering and VPN",
    "EndpointSecurity": "system security events",
    "LocalAuthentication": "Touch ID and passwords",
    "SystemExtensions": "system extensions",
    "ServiceManagement": "login items and background helpers",
    "CoreWLAN": "Wi-Fi information",
    "Speech": "speech recognition",
}

# Machine learning that runs on the device.
AI_FRAMEWORKS = {
    "CoreML": "Core ML",
    "Vision": "Vision (image analysis)",
    "NaturalLanguage": "Natural Language",
    "Speech": "Speech recognition",
    "SoundAnalysis": "Sound Analysis",
    "MLCompute": "ML Compute",
    "CreateML": "Create ML",
    "Translation": "Translation",
    "FoundationModels": "Foundation Models (Apple's on-device language model)",
}
AI_LIBRARIES = [
    (re.compile(r"(^|[^a-z])(lib)?llama", re.I), "llama.cpp"),
    (re.compile(r"(^|[^a-z])(lib)?ggml", re.I), "ggml"),
    (re.compile(r"(^|[^a-z])(lib)?whisper", re.I), "whisper.cpp"),
    (re.compile(r"(^|[^a-z])(lib)?mlx", re.I), "MLX"),
    (re.compile(r"onnxruntime", re.I), "ONNX Runtime"),
    (re.compile(r"tensorflow", re.I), "TensorFlow"),
    (re.compile(r"(^|[^a-z])(lib)?torch", re.I), "PyTorch"),
    (re.compile(r"executorch", re.I), "ExecuTorch"),
    (re.compile(r"ctranslate2", re.I), "CTranslate2"),
    (re.compile(r"sentencepiece", re.I), "SentencePiece (tokenizer)"),
    (re.compile(r"mediapipe", re.I), "MediaPipe"),
]
# Host names of services that run models for others. A name in a file is not proof of use.
AI_SERVICES = {
    "api.openai.com": "OpenAI",
    "openai.azure.com": "Azure OpenAI",
    "api.anthropic.com": "Anthropic",
    "generativelanguage.googleapis.com": "Google Gemini",
    "aiplatform.googleapis.com": "Google Vertex AI",
    "api.mistral.ai": "Mistral",
    "api.groq.com": "Groq",
    "api.cohere.com": "Cohere",
    "api.cohere.ai": "Cohere",
    "openrouter.ai": "OpenRouter",
    "api.together.xyz": "Together",
    "api.perplexity.ai": "Perplexity",
    "api.deepseek.com": "DeepSeek",
    "api.x.ai": "xAI",
    "api.replicate.com": "Replicate",
    "api-inference.huggingface.co": "Hugging Face Inference",
    "huggingface.co": "Hugging Face (models are downloaded from here)",
    "bedrock-runtime": "Amazon Bedrock",
    "api.elevenlabs.io": "ElevenLabs",
    "api.deepgram.com": "Deepgram",
    "api.assemblyai.com": "AssemblyAI",
    "api.stability.ai": "Stability AI",
    "api.fireworks.ai": "Fireworks AI",
    "api.cerebras.ai": "Cerebras",
    "api.moonshot.ai": "Moonshot AI",
    "api.moonshot.cn": "Moonshot AI",
    "api.minimax.io": "MiniMax",
    "api.z.ai": "Z.ai",
    "open.bigmodel.cn": "Zhipu AI",
    "dashscope.aliyuncs.com": "Alibaba Cloud Model Studio",
    "dashscope-intl.aliyuncs.com": "Alibaba Cloud Model Studio",
    "qianfan.baidubce.com": "Baidu Qianfan",
    "integrate.api.nvidia.com": "NVIDIA NIM",
    "api.studio.nebius.ai": "Nebius AI Studio",
    "api.atlascloud.ai": "Atlas Cloud",
    "aihubmix.com": "AIHubMix",
    "ai-gateway.vercel.sh": "Vercel AI Gateway",
    "models.github.ai": "GitHub Models",
    "router.huggingface.co": "Hugging Face Inference",
    "localhost:11434": "Ollama on this computer",
    "127.0.0.1:11434": "Ollama on this computer",
}
MODEL_SUFFIXES = {
    ".mlmodel": "Core ML",
    ".gguf": "GGUF",
    ".ggml": "GGML",
    ".safetensors": "safetensors",
    ".onnx": "ONNX",
    ".tflite": "TensorFlow Lite",
    ".pt": "PyTorch",
    ".pth": "PyTorch",
    ".ckpt": "checkpoint",
    ".pte": "ExecuTorch",
}
MODEL_DIR_SUFFIXES = {".mlmodelc": "Core ML (compiled)", ".mlpackage": "Core ML package"}
TOKENIZER_NAMES = {"tokenizer.json", "tokenizer.model", "tokenizer_config.json", "vocab.json", "merges.txt"}
MODEL_MAGIC = {b"GGUF": "GGUF", b"ggml": "GGML", b"ggjt": "GGML", b"lmgg": "GGML", b"tjgg": "GGML"}

# Hosts that appear in file formats and documentation, not in what the app talks to.
NOISE_HOSTS = {
    "www.apple.com",
    "crl.apple.com",  # certificate revocation URLs inside every code signature
    "ocsp.apple.com",
    "www.w3.org",
    "ns.adobe.com",
    "purl.org",
    "xml.org",
    "schemas.microsoft.com",
    "schemas.openxmlformats.org",
    "www.webrtc.org",
    "json-schema.org",
    "www.iana.org",
    "tools.ietf.org",
    "datatracker.ietf.org",
    "creativecommons.org",
    "www.gnu.org",
    "opensource.org",
    "www.apache.org",
    "www.opensource.org",
}
_URL_RE = re.compile(rb"(?:https?|wss?)://([A-Za-z0-9](?:[A-Za-z0-9.\-]{0,251}[A-Za-z0-9])?)")
_TLD_RE = re.compile(r"^[a-z0-9.\-]+\.[a-z]{2,24}$")
MAX_SCAN = 256 * 1024 * 1024
_GLUED_SCHEME_RE = re.compile(r"\.(com|org|net|io|ai|dev|sh|co|app)(?:https?|wss?)$")


def clean_hosts(hosts: Dict[str, int]) -> Dict[str, int]:
    """Drop host names that are another host glued to the text that follows it.

    Rust and Go binaries store strings back to back, without a terminator, so the URL
    "https://api.github.com" followed by the message "unable to..." reads as the host
    "api.github.comunable". A name is taken as glued when it is a host found elsewhere
    plus letters, or when its last label is a common ending plus the scheme of the next URL.
    """
    out: Dict[str, int] = {}
    names = set(hosts)
    for host, count in hosts.items():
        m = _GLUED_SCHEME_RE.search(host)
        if m:
            host = host[: m.start()] + "." + m.group(1)
        elif any(host != p and host.startswith(p) and host[len(p):].isalpha() for p in names):
            continue
        out[host] = max(out.get(host, 0), count)
    return dict(sorted(out.items()))


def entitlements(path: Path) -> dict:
    """The entitlements signed into a code object, as a dict (empty when there are none)."""
    r = subprocess.run(
        ["codesign", "-d", "--entitlements", "-", "--xml", str(path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    data = r.stdout
    start = data.find(b"<?xml")
    if start < 0:
        start = data.find(b"<plist")
    if r.returncode or start < 0:
        return {}
    try:
        d = plistlib.loads(data[start:])
    except Exception:
        return {}
    return d if isinstance(d, dict) else {}


def bundle_info(path: Path) -> dict:
    """The Info.plist of a nested bundle, wherever its kind keeps it."""
    for cand in (
        path / "Contents" / "Info.plist",
        path / "Resources" / "Info.plist",
        path / "Versions" / "Current" / "Resources" / "Info.plist",
        path / "Info.plist",
    ):
        if cand.is_file():
            return bundle.read_plist(cand) or {}
    versions = path / "Versions"
    if versions.is_dir():
        for v in sorted(versions.iterdir()):
            cand = v / "Resources" / "Info.plist"
            if cand.is_file() and not v.is_symlink():
                return bundle.read_plist(cand) or {}
    return {}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(root: Path) -> str:
    """One digest for a directory: the sorted list of relative paths and file hashes."""
    h = hashlib.sha256()
    for rel in bundle.iter_files(root):
        p = root / rel
        if p.is_file() and not p.is_symlink():
            h.update(str(rel).encode() + b"\0" + sha256_file(p).encode() + b"\n")
    return h.hexdigest()


class _Reader:
    def __init__(self, f, limit: int):
        self.f, self.left = f, limit

    def read(self, n: int) -> bytes:
        if n < 0 or n > self.left:
            raise ValueError("metadata too large")
        data = self.f.read(n)
        if len(data) != n:
            raise ValueError("truncated")
        self.left -= n
        return data

    def u32(self) -> int:
        return struct.unpack("<I", self.read(4))[0]

    def u64(self) -> int:
        return struct.unpack("<Q", self.read(8))[0]

    def string(self) -> str:
        return self.read(self.u64()).decode("utf-8", "replace")


_GGUF_SCALARS = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}


def gguf_metadata(path: Path, limit: int = 64 * 1024 * 1024) -> dict:
    """The general.* keys of a GGUF model file (name, architecture, license...)."""
    out: dict = {}
    try:
        with open(path, "rb") as f:
            r = _Reader(f, limit)
            if r.read(4) != b"GGUF":
                return {}
            out["gguf_version"] = r.u32()
            out["tensors"] = r.u64()
            count = r.u64()

            def value(t: int):
                if t in _GGUF_SCALARS:
                    fmt = _GGUF_SCALARS[t]
                    return struct.unpack(fmt, r.read(struct.calcsize(fmt)))[0]
                if t == 8:
                    return r.string()
                if t == 9:
                    et, n = r.u32(), r.u64()
                    if et in _GGUF_SCALARS:
                        r.read(struct.calcsize(_GGUF_SCALARS[et]) * n)
                    else:
                        for _ in range(n):
                            value(et)
                    return None
                raise ValueError("unknown type")

            for _ in range(min(count, 4096)):
                key = r.string()
                v = value(r.u32())
                if key.startswith("general.") and v is not None:
                    out[key[len("general."):]] = v if not isinstance(v, str) else v[:200]
    except (OSError, ValueError, struct.error):
        pass
    return out


def safetensors_metadata(path: Path) -> dict:
    try:
        with open(path, "rb") as f:
            (n,) = struct.unpack("<Q", f.read(8))
            if n > 100 * 1024 * 1024:
                return {}
            header = json.loads(f.read(n))
    except (OSError, ValueError, struct.error):
        return {}
    meta = header.get("__metadata__") or {}
    out = {"tensors": len([k for k in header if k != "__metadata__"])}
    out.update({k: str(v)[:200] for k, v in list(meta.items())[:8]})
    return out


def coreml_metadata(path: Path) -> dict:
    try:
        data = json.loads((path / "metadata.json").read_text())
    except (OSError, ValueError):
        return {}
    d = data[0] if isinstance(data, list) and data else data if isinstance(data, dict) else {}
    out = {}
    for k in ("author", "shortDescription", "generatedClassName", "license", "version"):
        if d.get(k):
            out[k] = str(d[k])[:200]
    if isinstance(d.get("modelType"), dict) and d["modelType"].get("name"):
        out["modelType"] = d["modelType"]["name"]
    for k, v in list((d.get("userDefinedMetadata") or {}).items())[:6]:
        out[f"user.{k}"] = str(v)[:200]
    return out


def find_models(app: Path, hash_files: bool = True) -> Tuple[List[dict], List[str], set]:
    """Model files and tokenizer files inside the app, and the paths to skip when scanning strings."""
    models: List[dict] = []
    tokenizers: List[str] = []
    skip: set = set()
    for dirpath, dirnames, filenames in os.walk(app):
        base = Path(dirpath)
        for d in sorted(dirnames):
            suffix = Path(d).suffix.lower()
            if suffix in MODEL_DIR_SUFFIXES:
                p = base / d
                size = sum(x.stat().st_size for x in p.rglob("*") if x.is_file() and not x.is_symlink())
                entry = {"path": str(p.relative_to(app)), "format": MODEL_DIR_SUFFIXES[suffix], "bytes": size}
                if hash_files:
                    entry["sha256"] = sha256_tree(p)
                if suffix == ".mlmodelc":
                    entry["metadata"] = coreml_metadata(p)
                models.append(entry)
        dirnames[:] = sorted(d for d in dirnames if Path(d).suffix.lower() not in MODEL_DIR_SUFFIXES)
        for name in sorted(filenames):
            p = base / name
            if p.is_symlink():
                continue
            rel = str(p.relative_to(app))
            suffix = p.suffix.lower()
            fmt = MODEL_SUFFIXES.get(suffix)
            if fmt is None and suffix in (".bin", ""):
                try:
                    with open(p, "rb") as f:
                        fmt = MODEL_MAGIC.get(f.read(4))
                except OSError:
                    fmt = None
            if fmt:
                entry = {"path": rel, "format": fmt, "bytes": p.stat().st_size}
                if hash_files:
                    entry["sha256"] = sha256_file(p)
                if fmt == "GGUF":
                    entry["metadata"] = gguf_metadata(p)
                elif fmt == "safetensors":
                    entry["metadata"] = safetensors_metadata(p)
                models.append(entry)
                skip.add(rel)
            elif name in TOKENIZER_NAMES:
                tokenizers.append(rel)
    return models, sorted(tokenizers), skip


def scan_strings(app: Path, skip: set) -> Tuple[Dict[str, int], Dict[str, dict], int]:
    """Host names in URLs, and names of AI services, found in the app's files."""
    hosts: Dict[str, int] = {}
    services: Dict[str, dict] = {}
    skipped = 0
    needles = [(k.encode(), k) for k in AI_SERVICES]
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_symlink() or not p.is_file() or str(rel) in skip:
            continue
        if p.stat().st_size > MAX_SCAN:
            skipped += 1
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        found = set()
        for m in _URL_RE.finditer(data):
            host = m.group(1).decode("ascii", "replace").lower().rstrip(".")
            if _TLD_RE.match(host) and host not in NOISE_HOSTS:
                found.add(host)
        for host in found:
            hosts[host] = hosts.get(host, 0) + 1
        for needle, name in needles:
            if needle in data:
                s = services.setdefault(name, {"provider": AI_SERVICES[name], "files": []})
                if len(s["files"]) < 5:
                    s["files"].append(str(rel))
    return clean_hosts(hosts), dict(sorted(services.items())), skipped


def linked_libraries(app: Path) -> dict:
    """What the app's binaries link, grouped: public and private system frameworks, system libraries, embedded code."""
    groups = {"system_frameworks": set(), "private_frameworks": set(), "system_libraries": set(), "embedded": set()}
    executables: List[str] = []
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_symlink() or not p.is_file() or not macho.is_macho_file(p):
            continue
        try:
            slices = macho.parse_file(p)
        except macho.MachOError:
            continue
        if any(s.filetype == 2 for s in slices):
            executables.append(str(rel))
        for s in slices:
            for lib in s.dylibs():
                m = re.match(r"/System/Library/(Private)?Frameworks/([^/]+)\.framework/", lib)
                if m:
                    groups["private_frameworks" if m.group(1) else "system_frameworks"].add(m.group(2))
                elif lib.startswith("/usr/lib/"):
                    groups["system_libraries"].add(lib[len("/usr/lib/"):])
                else:
                    groups["embedded"].add(lib.rsplit("/", 1)[-1])
    out = {k: sorted(v) for k, v in groups.items()}
    out["executables"] = sorted(executables)
    return out


def helpers(app: Path, info: dict) -> dict:
    """Code that can run outside the app's own window: login items, launch jobs, extensions, services."""
    lib = app / "Contents" / "Library"
    out: dict = {"launch_agents": [], "launch_daemons": [], "login_items": [], "privileged_helpers": [], "system_extensions": []}
    for key, sub in (("launch_agents", "LaunchAgents"), ("launch_daemons", "LaunchDaemons")):
        d = lib / sub
        if d.is_dir():
            for p in sorted(d.glob("*.plist")):
                job = bundle.read_plist(p) or {}
                out[key].append(
                    {
                        "file": p.name,
                        "label": job.get("Label"),
                        "program": job.get("BundleProgram") or job.get("Program") or " ".join(map(str, job.get("ProgramArguments", [])[:2])),
                        "run_at_load": bool(job.get("RunAtLoad")),
                        "keep_alive": bool(job.get("KeepAlive")),
                    }
                )
    for key, sub, pattern in (
        ("login_items", "LoginItems", "*.app"),
        ("privileged_helpers", "LaunchServices", "*"),
        ("system_extensions", "SystemExtensions", "*.systemextension"),
    ):
        d = lib / sub
        if d.is_dir():
            out[key] = sorted(p.name for p in d.glob(pattern))
    out["privileged_helpers"] = sorted(set(out["privileged_helpers"]) | set((info.get("SMPrivilegedExecutables") or {}).keys()))
    exts, xpcs = [], []
    for rel in bundle.iter_files(app):
        p = app / rel
        if not p.is_dir() or p.is_symlink():
            continue
        if p.suffix == ".appex":
            point = ((bundle_info(p).get("NSExtension") or {}).get("NSExtensionPointIdentifier")) or (
                (bundle_info(p).get("EXAppExtensionAttributes") or {}).get("EXExtensionPointIdentifier")
            )
            exts.append({"path": str(rel), "point": point})
        elif p.suffix == ".xpc":
            xpcs.append(str(rel))
    out["app_extensions"] = exts
    out["xpc_services"] = xpcs
    out["background_only"] = bool(info.get("LSUIElement") or info.get("LSBackgroundOnly"))
    return out


def components(app: Path) -> List[dict]:
    out = []
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_dir() and not p.is_symlink() and p.suffix in bundle.BUNDLE_SUFFIXES:
            info = bundle_info(p)
            out.append(
                {
                    "path": str(rel),
                    "kind": p.suffix.lstrip("."),
                    "identifier": info.get("CFBundleIdentifier"),
                    "version": info.get("CFBundleShortVersionString") or info.get("CFBundleVersion"),
                }
            )
    return out


def ai_inventory(app: Path, linked: dict, comps: List[dict], hash_files: bool = True) -> Tuple[dict, set]:
    models, tokenizers, skip = find_models(app, hash_files)
    frameworks = sorted(AI_FRAMEWORKS[f] for f in linked["system_frameworks"] if f in AI_FRAMEWORKS)
    names = set(linked["embedded"]) | {Path(c["path"]).name for c in comps}
    libraries = sorted({label for n in names for rx, label in AI_LIBRARIES if rx.search(n)})
    return {"models": models, "tokenizers": tokenizers, "frameworks": frameworks, "libraries": libraries, "services": {}}, skip


def profile_app(app: Path, hash_files: bool = True) -> dict:
    info = bundle.read_plist(app / "Contents" / "Info.plist") or {}
    base = bundle.inspect_app(app)
    linked = linked_libraries(app)
    comps = components(app)
    ai, skip = ai_inventory(app, linked, comps, hash_files)
    hosts, services, skipped = scan_strings(app, skip)
    ai["services"] = services
    ents = {}
    for exe in linked["executables"]:
        e = entitlements(app / exe)
        if e:
            ents[exe] = e
    count = total = 0
    for rel in bundle.iter_files(app):
        p = app / rel
        if p.is_symlink() or p.is_file():
            count += 1
            if not p.is_symlink():
                total += p.stat().st_size
    ats = info.get("NSAppTransportSecurity") or {}
    return {
        "name": app.name,
        "bundle_id": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleShortVersionString"),
        "build": info.get("CFBundleVersion"),
        "minimum_os": info.get("LSMinimumSystemVersion"),
        "archs": base.get("archs", []),
        "toolchain": base.get("toolchain", {}),
        "signature": {
            "signed": base["signature"].get("signed", False),
            "team": base["signature"].get("team"),
            "authority": (base["signature"].get("authority") or [None])[0],
            "flags": base["signature"].get("flags"),
            "notarization_ticket": base.get("notarization_ticket", False),
            "gatekeeper": base.get("gatekeeper", {}),
        },
        "entitlements": ents,
        "usage_descriptions": {k: str(v) for k, v in info.items() if k.endswith("UsageDescription")},
        "url_schemes": sorted(s for t in info.get("CFBundleURLTypes") or [] for s in t.get("CFBundleURLSchemes") or []),
        "transport_security": {
            "allows_arbitrary_loads": bool(ats.get("NSAllowsArbitraryLoads")),
            "exception_domains": sorted((ats.get("NSExceptionDomains") or {}).keys()),
        },
        "update_feed": info.get("SUFeedURL"),
        "helpers": helpers(app, info),
        "components": comps,
        "linked": {k: v for k, v in linked.items() if k != "executables"},
        "hosts": hosts,
        "ai": ai,
        "files": {"count": count, "bytes": total, "not_scanned_for_strings": skipped + len(skip)},
    }


def profile(path: str, hash_files: bool = True) -> dict:
    with bundle.open_input(path) as opened:
        p = profile_app(opened.app, hash_files)
        p["input"] = {"path": str(opened.source), "container": opened.container}
        p["input"].update(opened.extra)
        if opened.container != "app":
            p["input"]["sha256"] = sha256_file(opened.source)
        return p


def published_hashes(repo: str, fetch: Optional[Callable[[str], bytes]] = None) -> Dict[str, str]:
    """SHA-256 of the files a model publisher lists on Hugging Face: {sha256: path}."""
    url = f"https://huggingface.co/api/models/{repo}/tree/main?recursive=true"
    if fetch is None:
        from urllib.request import Request, urlopen

        def fetch(u: str) -> bytes:
            with urlopen(Request(u, headers={"User-Agent": "rebild"}), timeout=30) as r:
                return r.read()

    out: Dict[str, str] = {}
    for item in json.loads(fetch(url)):
        oid = (item.get("lfs") or {}).get("oid")
        if oid:
            out[oid.lower()] = item.get("path", "")
    return out


def check_models(models: List[dict], repos: List[str], fetch: Optional[Callable[[str], bytes]] = None) -> List[dict]:
    """Say which model files are byte for byte a file published in one of the given repositories."""
    out = []
    listings = {}
    for repo in repos:
        try:
            listings[repo] = published_hashes(repo, fetch)
        except Exception as e:  # network or format problems are reported, not fatal
            out.append({"repo": repo, "error": str(e)})
    for m in models:
        digest = m.get("sha256")
        hit = next(((repo, files[digest]) for repo, files in listings.items() if digest in files), None)
        out.append({"path": m["path"], "sha256": digest, "published_as": f"{hit[0]}/{hit[1]}" if hit else None})
    return out

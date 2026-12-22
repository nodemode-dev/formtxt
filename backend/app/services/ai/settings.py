import json
import os
import re
import threading
import urllib.parse

from app.core import config
from app.services import secrets

DEFAULTS = {
    "enabled": False,
    "provider": "anthropic",
    "model": "claude-sonnet-4-5",
    "baseUrl": "",
    "key": "",
    "imageModel": "",
    "imageBaseUrl": "",
    "imageKey": "",
    "effort": "balanced",
}
STORED = ("imageModel", "imageBaseUrl", "imageKey", "effort")
EFFORTS = ("fast", "balanced", "thorough")
PRESETS = (
    {"id": "opencode-zen", "name": "OpenCode", "base_url": "https://opencode.ai/inference/openai/v1", "local": False},
    {"id": "opencode-go", "name": "OpenCode Go", "base_url": "https://opencode.ai/zen/go/v1", "local": False},
    {"id": "anthropic", "name": "Anthropic", "base_url": "https://api.anthropic.com/v1", "local": False},
    {"id": "openai", "name": "OpenAI", "base_url": "https://api.openai.com/v1", "local": False},
    {"id": "xai", "name": "xAI", "base_url": "https://api.x.ai/v1", "local": False},
    {"id": "google", "name": "Google", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "local": False},
    {"id": "openrouter", "name": "OpenRouter", "base_url": "https://openrouter.ai/api/v1", "local": False},
    {"id": "ollama", "name": "Ollama", "base_url": "http://127.0.0.1:11434/v1", "local": True},
    {"id": "lmstudio", "name": "LM Studio", "base_url": "http://127.0.0.1:1234/v1", "local": True},
)
PRESET = {p["id"]: p for p in PRESETS}
LOCAL_PORTS = {11434: "ollama", 1234: "lmstudio"}
MODELS = {
    "anthropic": ["claude-sonnet-4-5", "claude-opus-4-1", "claude-haiku-4-5"],
    "openai": ["gpt-4o-mini", "gpt-4o"],
}
SECRETS = ("imageKey",)
CUSTOM_ID = re.compile(r"^custom-\d{1,4}$")
_lock = threading.Lock()


class AIError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def _path():
    return config.data_dir() / "ai.json"


def key_name(pid: str) -> str:
    return f"provider-{pid}"


def _entry(p: dict) -> dict:
    return {"id": p["id"], "kind": "preset", "name": p["name"], "base_url": p["base_url"], "model": "", "key_ref": f"provider:{p['id']}"}


def find(data: dict, pid: str | None = None) -> dict | None:
    want = pid or data.get("active")
    return next((p for p in data["list"] if p["id"] == want), None)


def normalised(raw: object) -> dict:
    data = raw if isinstance(raw, dict) else {}
    rows: dict[str, dict] = {}
    for p in data.get("list") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        known = PRESET.get(pid)
        if pid in rows or not (known or (p.get("kind") == "custom" and CUSTOM_ID.match(pid))):
            continue
        rows[pid] = {"id": pid, "kind": "preset" if known else "custom",
                     "name": known["name"] if known else (str(p.get("name") or "").strip()[:80] or "My provider"),
                     "base_url": str(p.get("base_url") or "").strip().rstrip("/")[:300] or (known["base_url"] if known else ""),
                     "model": str(p.get("model") or "").strip()[:120], "key_ref": f"provider:{pid}"}
    out = [rows.get(p["id"]) or _entry(p) for p in PRESETS] + [r for r in rows.values() if r["kind"] == "custom"]
    active = str(data.get("active") or "")
    return {"active": active if any(p["id"] == active for p in out) else DEFAULTS["provider"], "list": out}


def _which(url: str) -> str:
    if not url:
        return "openai"
    for p in PRESETS:
        if url == p["base_url"]:
            return p["id"]
    parts = urllib.parse.urlparse(url)
    if parts.hostname in ("127.0.0.1", "localhost", "::1") and parts.port in LOCAL_PORTS:
        return LOCAL_PORTS[parts.port]
    return "custom-1"


def _migrate(raw: dict) -> dict:
    old = str(raw.get("provider") or DEFAULTS["provider"])
    url = str(raw.get("baseUrl") or "").strip().rstrip("/")
    model = str(raw.get("model") or "").strip()[:120] or (DEFAULTS["model"] if old == "anthropic" else "")
    data = normalised({})
    if old == "anthropic":
        pid = "anthropic"
        if url and not url.endswith("/v1"):
            url += "/v1"
    else:
        pid = _which(url)
    if pid not in PRESET:
        data["list"].append({"id": pid, "kind": "custom", "name": "My provider", "base_url": url, "model": "", "key_ref": f"provider:{pid}"})
    entry = find(data, pid)
    entry["model"] = model
    if url:
        entry["base_url"] = url
    data["active"] = pid
    old_key = secrets.get("ai-key") or str(raw.get("key") or "")
    if old_key:
        secrets.put(key_name(pid), old_key)
        secrets.delete("ai-key")
    return {**{k: raw[k] for k in STORED if k in raw}, "assistant": {"enabled": bool(raw.get("enabled"))}, "providers": data}


def _read(keys: bool = False) -> dict:
    try:
        raw = json.loads(_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = None
    if not isinstance(raw, dict):
        raw = {}
    if not isinstance(raw.get("providers"), dict):
        raw = _migrate(raw)
        _write(raw)
    assistant = raw.get("assistant") if isinstance(raw.get("assistant"), dict) else {}
    stored = {k: raw.get(k, DEFAULTS[k]) for k in STORED}
    stored.update(providers=normalised(raw.get("providers")), assistant={"enabled": bool(assistant.get("enabled"))})
    old = ("ai-imageKey", lambda: str(raw.get("imageKey") or "") or None, lambda: _blank(raw, "imageKey"))
    stored["imageKey"] = (secrets.get(*old) or "") if keys else ""
    stored["imageKeySet"], stored["imageKeyLast4"] = secrets.summary(*old)
    return stored


def _flat(stored: dict, keys: bool = False) -> dict:
    p = find(stored["providers"])
    kept, last4 = secrets.summary(key_name(p["id"]))
    return {**stored, "enabled": stored["assistant"]["enabled"], "provider": p["id"], "name": p["name"], "kind": p["kind"],
            "model": p["model"], "baseUrl": p["base_url"], "key": (secrets.get(key_name(p["id"])) or "") if keys else "", "keySet": kept, "keyLast4": last4}


def local(s: dict) -> bool:
    return s["kind"] == "custom" or bool(PRESET.get(s["provider"], {}).get("local"))


def load() -> dict:
    with _lock:
        return _flat(_read(True), True)


def look() -> dict:
    with _lock:
        return _flat(_read())


def _blank(raw: dict, k: str) -> None:
    raw[k] = ""
    _write(raw)


def _write(data: dict) -> None:
    data = {**{k: data[k] for k in ("assistant", "providers", *STORED) if k in data}, **{k: "" for k in SECRETS}}
    p = _path()
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    tmp.replace(p)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def clean_url(raw: str) -> str:
    raw = (raw or "").strip().rstrip("/")
    if not raw:
        return ""
    p = urllib.parse.urlparse(raw)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise AIError(400, "The address must start with http:// or https://.")
    return raw[:300]


def _plain_key(raw: object) -> str:
    return "".join(ch for ch in str(raw) if ch.isprintable() and not ch.isspace())[:400]


def save(patch: dict) -> dict:
    with _lock:
        st = _read()
        data = st["providers"]
        if "enabled" in patch:
            st["assistant"] = {"enabled": bool(patch["enabled"])}
        if patch.get("addCustom"):
            pid = next(f"custom-{n}" for n in range(1, 10000) if not find(data, f"custom-{n}"))
            data["list"].append({"id": pid, "kind": "custom", "name": "My provider", "base_url": "", "model": "", "key_ref": f"provider:{pid}"})
            data["active"] = pid
        if "provider" in patch:
            if not find(data, str(patch["provider"] or "")):
                raise AIError(400, "There is no such provider; choose one of the presets or one of your own.")
            data["active"] = patch["provider"]
        if patch.get("removeProvider"):
            gone = find(data, str(patch["removeProvider"]))
            if not gone or gone["kind"] != "custom":
                raise AIError(400, "Only a provider of your own can be removed.")
            data["list"].remove(gone)
            secrets.delete(key_name(gone["id"]))
            if data["active"] == gone["id"]:
                data["active"] = DEFAULTS["provider"]
        p = find(data)
        if "name" in patch and p["kind"] == "custom":
            p["name"] = str(patch["name"] or "").strip()[:80] or "My provider"
        if "model" in patch:
            p["model"] = str(patch["model"] or "").strip()[:120]
        if "effort" in patch:
            if patch["effort"] not in EFFORTS:
                raise AIError(400, "The effort must be fast, balanced or thorough.")
            st["effort"] = patch["effort"]
        if "baseUrl" in patch:
            url = clean_url(str(patch["baseUrl"] or ""))
            if not url and p["kind"] == "custom":
                raise AIError(400, "A provider of your own needs an address, such as https://example.com/v1.")
            p["base_url"] = url or PRESET[p["id"]]["base_url"]
        if "imageBaseUrl" in patch:
            st["imageBaseUrl"] = clean_url(str(patch["imageBaseUrl"] or ""))
        if "imageModel" in patch:
            st["imageModel"] = str(patch["imageModel"] or "").strip()[:120]
        if "key" in patch and str(patch["key"] or "").strip():
            secrets.put(key_name(p["id"]), _plain_key(patch["key"]))
        if patch.get("clearKey"):
            secrets.delete(key_name(p["id"]))
        if "imageKey" in patch and str(patch["imageKey"] or "").strip():
            secrets.put("ai-imageKey", _plain_key(patch["imageKey"]))
        if patch.get("clearImageKey"):
            secrets.delete("ai-imageKey")
        st["imageKeySet"], st["imageKeyLast4"] = secrets.summary("ai-imageKey")
        _write(st)
        return _flat(st)


def base_url(s: dict) -> str:
    return s["baseUrl"]


def image_target(s: dict) -> tuple[str, str] | None:
    if s["imageBaseUrl"]:
        return s["imageBaseUrl"], s["imageKey"] or s["key"]
    if s["provider"] != "anthropic":
        return base_url(s), s["key"]
    return None


def needs_key(s: dict) -> bool:
    return s["kind"] == "preset" and not local(s) and not s["keySet"]


def public(s: dict) -> dict:
    from app.services.ai import providers

    return {
        "enabled": s["enabled"], "provider": s["provider"], "name": s["name"], "kind": s["kind"], "local": local(s), "model": s["model"],
        "baseUrl": s["baseUrl"], "defaultBaseUrl": PRESET.get(s["provider"], {}).get("base_url", ""), "keySet": s["keySet"], "needsKey": needs_key(s),
        "imageModel": s["imageModel"], "imageBaseUrl": s["imageBaseUrl"], "imageKeySet": s["imageKeySet"],
        "keyLast4": s["keyLast4"], "imageKeyLast4": s["imageKeyLast4"],
        "imageAvailable": image_target(s) is not None, "effort": s["effort"], "efforts": list(EFFORTS),
        "models": providers.known_models(s) or MODELS.get(s["provider"], []),
        "providers": [{"id": p["id"], "name": p["name"], "kind": p["kind"]} for p in s["providers"]["list"]],
    }


def require_enabled() -> dict:
    s = load()
    if not s["enabled"]:
        raise AIError(403, "AI is turned off. Turn it on in AI settings first.")
    if needs_key(s):
        raise AIError(401, f"Add your {s['name']} API key in AI settings.")
    if not s["baseUrl"]:
        raise AIError(400, f"{s['name']} has no address yet. Set it in AI settings.")
    if not s["model"]:
        raise AIError(400, f"Choose a model for {s['name']} in AI settings.")
    return s

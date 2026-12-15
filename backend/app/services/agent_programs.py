from __future__ import annotations

import json
import os
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

from app.core import config
from app.services import agent_lookup, agents, claude_code, terminal

agent_lookup.register("opencode", "OpenCode", ("opencode",), setting="opencodeBin", install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), setting="ollamaBin", install="curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="irm https://ollama.com/install.ps1 | iex", windows=("local:Programs/Ollama",), mac_files=("Ollama.app/Contents/Resources/ollama",))
agent_lookup.PROGRAMS["grok"]["title"] = "Grok Build"
PROGRAMS = {
    "codex": {"bin": "codex", "title": "Codex", "install": "npm install -g @openai/codex"},
    "cursor": {"bin": "cursor-agent", "title": "Cursor", "install": "curl https://cursor.com/install -fsS | bash"},
    "antigravity": {"bin": "agy", "title": "Antigravity", "install": agent_lookup.install("antigravity")},
    "grok": {"bin": "grok", "title": "Grok Build", "install": agent_lookup.install("grok")},
    "opencode": {"bin": "opencode", "title": "OpenCode", "install": agent_lookup.install("opencode")},
    "ollama": {"bin": "ollama", "title": "Ollama", "install": agent_lookup.install("ollama")},
}
TABS = ("codex", "cursor", "antigravity", "grok", "opencode", "ollama")
OWN_FOLDER = ("antigravity", "grok")
MCP_URL_VAR = "FORMTXT_MCP_URL"
OPENCODE_VAR = "OPENCODE_CONFIG"
OLLAMA_WAIT = 15.0
SERVER = "formtxt_tab"
_cache: dict = {"at": 0.0, "value": None}


def find(kind: str) -> str | None:
    return claude_code.located(kind).path


def tab_folder(kind: str) -> Path:
    folder = config.data_dir() / "agent-tabs" / kind
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _mcp_file(folder: Path) -> Path:
    return folder / ".mcp.json" if folder.name == "grok" else folder / ".agents" / "mcp_config.json"


def _entry(folder: Path, port: int, token: str) -> dict:
    url = f"http://127.0.0.1:{port}/mcp"
    if folder.name == "grok":
        return {"type": "http", "url": url, "headers": {agents.INAPP_HEADER: token}}
    return {"serverUrl": url, "headers": {agents.INAPP_HEADER: token}}


def _servers(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise OSError(f"{path} is not an MCP servers file FormTxt can read, so it was left alone")
    return data


def _replace(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=2) + "\n")
    os.replace(part, path)


def write_tab_entry(folder: Path, port: int, token: str) -> None:
    path = _mcp_file(folder)
    data = _servers(path)
    data.setdefault("mcpServers", {})[SERVER] = _entry(folder, port, token)
    _replace(path, data)


def remove_tab_entry(folder: Path, token: str) -> None:
    path = _mcp_file(folder)
    try:
        data = _servers(path)
        entry = data.get("mcpServers", {}).get(SERVER)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get(agents.INAPP_HEADER) != token:
            return
        del data["mcpServers"][SERVER]
        _replace(path, data)
    except (OSError, ValueError):
        return


def ollama_provider() -> dict:
    from app.services.ai import settings

    return settings.find(settings.load()["providers"], "ollama") or {}


def _ollama_note(row: dict) -> dict:
    if row.get("installed"):
        return row
    address = ollama_provider().get("base_url") or ""
    try:
        with urllib.request.urlopen(urllib.request.Request(address + "/models", headers={"Accept": "application/json"}), timeout=1.5) as r:
            r.read(4096)
    except (OSError, ValueError):
        return row
    return row | {"note": f"An Ollama server answers at {address}. Choose Ollama in Preferences, AI to use its models in FormTxt's AI features."}


def status(fresh: bool = False) -> dict:
    out = {}
    for kind, p in PROGRAMS.items():
        found = claude_code.located(kind, fresh)
        out[kind] = agent_lookup.answer(found, p["install"], claude_code.OTHERWISE) | {"signedIn": None, "install": "" if found.state == "runs" else p["install"], "title": p["title"], "label": p["title"]}
    out["ollama"] = _ollama_note(out["ollama"])
    return out


def version(path: str) -> str | None:
    try:
        out = agent_lookup.run([path, "--version"], claude_code.child_env(path), claude_code.CHECK_WAIT)
    except (OSError, subprocess.SubprocessError):
        return None
    return next((word for word in out.stdout.split() if word[:1].isdigit()), None)


def report(fresh: bool = False) -> dict:
    if fresh or _cache["value"] is None or time.time() - _cache["at"] >= 60:
        found = {}
        for kind, p in PROGRAMS.items():
            located = claude_code.located(kind, fresh)
            found[kind] = agent_lookup.answer(located, p["install"], claude_code.OTHERWISE) | {"signedIn": None, "install": p["install"], "title": p["title"], "label": p["title"]}
        found["ollama"] = _ollama_note(found["ollama"])
        _cache.update(at=time.time(), value=found)
    return {"claude": {**claude_code.info(fresh=fresh), "title": "Claude Code"}, **_cache["value"]}


def codex_args(port: int, plain: bool = False) -> list[str]:
    if plain:
        return ["-c", f"mcp_servers.{SERVER}.url=http://127.0.0.1:{port}/mcp",
                "-c", f"mcp_servers.{SERVER}.env_http_headers.{agents.INAPP_HEADER}={claude_code.INAPP_VAR}"]
    return ["-c", f'mcp_servers.{SERVER}.url="http://127.0.0.1:{port}/mcp"',
            "-c", f'mcp_servers.{SERVER}.env_http_headers={{"{agents.INAPP_HEADER}"="{claude_code.INAPP_VAR}"}}']


def tab_argv(kind: str, path: str, port: int) -> list[str]:
    try:
        return agent_lookup.start_argv([path] + (codex_args(port) if kind == "codex" else []))
    except agent_lookup.CommandLineRefused:
        if kind != "codex" or not agent_lookup.windows():
            raise
    return agent_lookup.start_argv([path] + codex_args(port, plain=True))


def cursor_config(folder: str) -> str | None:
    path = Path(folder) / ".cursor" / "mcp.json"
    entry = {"url": "${env:" + MCP_URL_VAR + "}", "headers": {agents.INAPP_HEADER: "${env:" + claude_code.INAPP_VAR + "}"}}
    try:
        current = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        return None
    servers = current.get("mcpServers", {}) if isinstance(current, dict) else None
    if not isinstance(servers, dict):
        return None
    if servers.get(SERVER) == entry:
        return str(path)
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(mode=0o700, exist_ok=True)
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as fh:
            json.dump({**current, "mcpServers": {**servers, SERVER: entry}}, fh, indent=2)
        os.replace(tmp, path)
    except OSError:
        return None
    return str(path)


def opencode_config() -> Path:
    folder = config.data_dir() / "agent-files"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    entry = {"type": "remote", "url": "{env:" + MCP_URL_VAR + "}", "enabled": True, "headers": {agents.INAPP_HEADER: "{env:" + claude_code.INAPP_VAR + "}"}}
    path = folder / "opencode-tab.json"
    _replace(path, {"$schema": "https://opencode.ai/config.json", "mcp": {SERVER: entry}})
    return path


def ollama_argv(path: str) -> list[str]:
    chosen = ollama_provider().get("model") or ""
    if not chosen:
        try:
            out = agent_lookup.run([path, "list"], claude_code.child_env(path), OLLAMA_WAIT)
            rows = [line.split()[0] for line in (out.stdout or "").splitlines()[1:] if line.strip()]
        except (OSError, subprocess.SubprocessError):
            rows = []
        chosen = rows[0] if rows else ""
    return agent_lookup.start_argv([path, "run", chosen] if chosen else [path, "list"])


def open_terminal(kind: str, port: int, cols: int, rows: int, document_folder: str | None = None) -> dict:
    if kind not in TABS:
        raise ValueError(f"No agent program called {kind}")
    found = claude_code.usable(kind)
    if found.state != "runs":
        raise LookupError(claude_code.said(found))
    path = found.path
    if kind == "ollama":
        session = terminal.open_session(claude_code.workdir(document_folder), cols, rows, PROGRAMS[kind]["title"], ollama_argv(path), terminal.base_env(), kind)
        return session.describe()
    argv = tab_argv(kind, path, port)
    own = tab_folder(kind) if kind in OWN_FOLDER else None
    folder = str(own) if own else claude_code.workdir(document_folder)
    if kind == "cursor":
        cursor_config(folder)
    token = agents.issue()
    env = claude_code.terminal_env(token, path, {MCP_URL_VAR: f"http://127.0.0.1:{port}/mcp"})
    if kind == "opencode":
        env[OPENCODE_VAR] = str(opencode_config())
    try:
        if own:
            write_tab_entry(own, port, token)
        session = terminal.open_session(folder, cols, rows, PROGRAMS[kind]["title"], argv, env, kind)
    except BaseException:
        agents.revoke(token)
        if own:
            remove_tab_entry(own, token)
        raise
    session.on_close.append(lambda: agents.revoke(token))
    if own:
        session.on_close.append(lambda: remove_tab_entry(own, token))
    return session.describe()


TITLES = {"claude": "Claude Code", **{kind: p["title"] for kind, p in PROGRAMS.items()}}


def _forget_when_done(session: terminal.Session) -> None:
    def wait() -> None:
        while session.alive:
            time.sleep(1.0)
        agent_lookup.forget()
        _cache["value"] = None
        claude_code._cache["value"] = None
    threading.Thread(target=wait, name=f"install-{session.id}", daemon=True).start()


def install_tab(kind: str, cols: int, rows: int) -> dict:
    title = f"Install {TITLES[kind]}"
    argv = agent_lookup.install_argv(kind, terminal.base_env())
    if not argv:
        raise LookupError(f"FormTxt has no install command for {TITLES[kind]} on this computer.")
    running = next((s for s in terminal.SESSIONS.values() if s.kind == "shell" and s.alive and s.title == title), None)
    if running is not None:
        return running.describe() | {"install": agent_lookup.install(kind)}
    shown = f"\x1b[1m$ {agent_lookup.install(kind)}\x1b[0m\r\n"
    session = terminal.open_session(str(Path.home()), cols, rows, title, argv, terminal.base_env(), "shell", shown)
    _forget_when_done(session)
    return session.describe() | {"install": agent_lookup.install(kind)}

import importlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent

APP_ID = "formtxt"
APP_MODULE = "app.main:app"
ENV_PREFIX = "FORMTXT"
DATA_ENV = "FORMTXT_DATA_DIR"
PORT_ENV = "FORMTXT_ENGINE_PORT"
ENGINE_PORT = 8210
HEALTH_PATH = "/api/health"
VERSION_PATH = "/api/version"
VERSION_KEY = "version"
WINDOW_ORIGINS = ["http://localhost:5210", "http://127.0.0.1:5210", "http://localhost:5310", "tauri://localhost", "http://tauri.localhost"]
WS_PATH = "/api/live"
VERSION_SITES = [
    ("README.md", r"^Version (\S+) ·"),
    ("README.md", r"badge/status-Live%20--%20v([0-9.]+)-"),
    ("backend/app/__init__.py", r'^__version__ = "([^"]+)"'),
    ("frontend/package.json", r'^  "version": "([^"]+)"'),
    ("frontend/src/version.ts", r"^export const VERSION = '([^']+)'"),
    ("src-tauri/Cargo.toml", r'^version = "([^"]+)"'),
    ("src-tauri/tauri.conf.json", r'^  "version": "([^"]+)"'),
]
STRIP_EXEMPT = []

_SANDBOX = Path(tempfile.mkdtemp(prefix=f"{APP_ID}-tests-"))
for _name in ("data", "home"):
    (_SANDBOX / _name).mkdir()
os.environ[DATA_ENV] = str(_SANDBOX / "data")
os.environ[PORT_ENV] = str(ENGINE_PORT)
os.environ["HOME"] = str(_SANDBOX / "home")
os.environ["USERPROFILE"] = str(_SANDBOX / "home")
for _key in [k for k in os.environ if k.startswith(f"{ENV_PREFIX}_") and k not in (DATA_ENV, PORT_ENV)]:
    os.environ.pop(_key)
AGENT_STAND_INS = ("claude", "codex", "cursor-agent", "agent", "agy")
AGENT_CALLS = _SANDBOX / "agent-calls.log"
AGENT_SHELL = """#!/bin/sh
script=""
while [ $# -gt 0 ]; do
  case "$1" in -c) shift; script="$1" ;; esac
  shift
done
if [ -n "$script" ]; then exec /bin/sh -c "$script"; fi
exec /bin/sh
"""
_agent_calls: list[str] = []
if os.name != "nt":
    for _name in ("bin", "shell", "tools"):
        (_SANDBOX / _name).mkdir()
    _node = shutil.which("node")
    if _node:
        (_SANDBOX / "tools" / "node").symlink_to(os.path.realpath(_node))
    for _name in AGENT_STAND_INS:
        (_SANDBOX / "bin" / _name).write_text(f'#!/bin/sh\necho "{_name} $*" >> "{AGENT_CALLS}"\nif [ "$1" = "--version" ]; then echo "0.0.0 (stand-in)"; exit 0; fi\nexit 1\n')
        (_SANDBOX / "bin" / _name).chmod(0o755)
    (_SANDBOX / "shell" / "zsh").write_text(AGENT_SHELL)
    (_SANDBOX / "shell" / "zsh").chmod(0o755)
    os.environ["SHELL"] = str(_SANDBOX / "shell" / "zsh")
    os.environ["PATH"] = os.pathsep.join([str(_SANDBOX / "bin"), str(_SANDBOX / "tools"), "/usr/bin", "/bin", "/usr/sbin", "/sbin"])
    for _key in ("NPM_CONFIG_PREFIX", "npm_config_prefix", "PNPM_HOME", "VOLTA_HOME", "BUN_INSTALL", "NVM_SYMLINK"):
        os.environ.pop(_key, None)
sys.path.insert(0, str(BACKEND))


@pytest.fixture(autouse=True)
def only_stand_in_agent_programs(monkeypatch):
    agent_lookup = importlib.import_module("app.services.agent_lookup")
    monkeypatch.setattr(agent_lookup, "system_folders", lambda platform=None: [])


def pytest_sessionfinish(session, exitstatus):
    try:
        _agent_calls.extend(AGENT_CALLS.read_text(encoding="utf-8").splitlines())
    except OSError:
        pass
    shutil.rmtree(_SANDBOX, ignore_errors=True)


def pytest_terminal_summary(terminalreporter):
    terminalreporter.write_line(f"agent program stand-ins started {len(_agent_calls)} time(s): " + (", ".join(sorted(set(_agent_calls))) or "none"))


def own_origin():
    return f"http://127.0.0.1:{ENGINE_PORT}"


@pytest.fixture(scope="session")
def app():
    module, _, attr = APP_MODULE.partition(":")
    return getattr(importlib.import_module(module), attr)


@pytest.fixture(scope="session")
def client(app):
    from fastapi.testclient import TestClient

    with TestClient(app, base_url=own_origin(), headers=window_headers()) as c:
        yield c


def window_headers():
    key = importlib.import_module("app.core.window_key")
    return {key.HEADER: key.KEY}


@pytest.fixture(scope="session")
def bare(client, app):
    from fastapi.testclient import TestClient

    return TestClient(app, base_url=own_origin())


@pytest.fixture(scope="session")
def repo_versions():
    found = {}
    for rel, pattern in VERSION_SITES:
        text = (REPO / rel).read_text(encoding="utf-8")
        match = re.search(pattern, text, re.MULTILINE)
        found[rel if rel not in found else f"{rel} {pattern}"] = match.group(1) if match else None
    return found


@pytest.fixture(scope="session")
def repo_version(repo_versions):
    return next(iter(repo_versions.values()))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def get_json(url, timeout=2.0):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode("utf-8") or "null")


@pytest.fixture(scope="session")
def engine():
    port = free_port()
    data = _SANDBOX / "engine-data"
    data.mkdir()
    env = dict(os.environ, **{DATA_ENV: str(data), PORT_ENV: str(port)})
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", APP_MODULE, "--host", "127.0.0.1", "--port", str(port)],
        cwd=BACKEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    base = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 60
    ready = False
    while time.monotonic() < deadline and proc.poll() is None:
        try:
            status, _ = get_json(base + HEALTH_PATH)
            ready = status == 200
        except OSError:
            ready = False
        if ready:
            break
        time.sleep(0.25)
    if not ready:
        proc.kill()
        out = proc.communicate(timeout=5)[0].decode("utf-8", "replace")
        raise RuntimeError(f"engine did not answer {HEALTH_PATH} within 60 s:\n{out[-4000:]}")
    yield {"base": base, "port": port, "data": data, "env": env, "proc": proc}
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


STAND_IN_SHELL = """#!/bin/sh
script=""
while [ $# -gt 0 ]; do
  if [ "$1" = "-c" ]; then shift; script="$1"; fi
  shift
done
if [ -f "$HOME/.shell-path" ]; then PATH="$(cat "$HOME/.shell-path"):$PATH"; export PATH; fi
exec /bin/sh -c "$script"
"""
STAND_IN = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "9.9.9 (stand-in)"; exit 0; fi
echo "stand-in started"
read line
"""
SYSTEM_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
FOLDER_VARS = ("NPM_CONFIG_PREFIX", "npm_config_prefix", "PNPM_HOME", "VOLTA_HOME", "BUN_INSTALL", "NVM_SYMLINK")


def stand_in(path, text=STAND_IN):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)
    return path


@pytest.fixture
def dock_start(tmp_path, monkeypatch):
    from app.services import agent_lookup, agent_programs, claude_code

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("SHELL", str(stand_in(tmp_path / "zsh", STAND_IN_SHELL)))
    monkeypatch.setenv("PATH", SYSTEM_PATH)
    for name in [n for names in claude_code.OVERRIDES.values() for n in names] + list(FOLDER_VARS):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(agent_lookup, "system_folders", lambda platform=None: [])
    claude_code._cache.update(at=0.0, value=None)
    agent_programs._cache.update(at=0.0, value=None)
    agent_lookup.forget()
    yield home
    claude_code._cache.update(at=0.0, value=None)
    agent_programs._cache.update(at=0.0, value=None)
    agent_lookup.forget()

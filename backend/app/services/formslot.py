from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import threading

from app.core import config

PROTOCOL = "2025-11-25"
WAIT = 60.0
_lock = threading.Lock()
_pending_lock = threading.Lock()
_held: dict = {}


class FormSlotError(RuntimeError):
    pass


def program() -> str | None:
    given = config.env("FORMSLOT_BIN") or ""
    if given and os.path.isfile(given) and os.access(given, os.X_OK):
        return given
    return shutil.which("formslot")


def _send(proc: subprocess.Popen, message: dict) -> None:
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()


def _read(proc: subprocess.Popen, pending: dict) -> None:
    for line in proc.stdout:
        try:
            got = json.loads(line)
        except ValueError:
            continue
        if not isinstance(got, dict) or "id" not in got:
            continue
        with _pending_lock:
            slot = pending.get(got["id"])
        if slot is not None:
            slot["answer"] = got
            slot["ready"].set()
    with _pending_lock:
        for slot in pending.values():
            slot["ready"].set()


def _ask(proc: subprocess.Popen, mid: int, message: dict) -> dict:
    pending = _held["pending"]
    slot = {"ready": threading.Event()}
    with _pending_lock:
        pending[mid] = slot
    try:
        _send(proc, message)
        slot["ready"].wait(WAIT)
    finally:
        with _pending_lock:
            pending.pop(mid, None)
    answer = slot.get("answer")
    if answer is None:
        raise FormSlotError("FormSlot gave no answer")
    if "error" in answer:
        raise FormSlotError(str((answer["error"] or {}).get("message") or answer["error"]))
    return answer.get("result") or {}


def _process() -> subprocess.Popen:
    proc = _held.get("proc")
    if proc is not None and proc.poll() is None:
        return proc
    path = program()
    if not path:
        raise FormSlotError("FormSlot is not in this build")
    proc = subprocess.Popen([path, "mcp"], cwd=str(config.documents_dir()), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            text=True, bufsize=1)
    _held.update(proc=proc, next=1, pending={})
    threading.Thread(target=_read, args=(proc, _held["pending"]), name="formslot-reader", daemon=True).start()
    _held["server"] = _ask(proc, 0, {"jsonrpc": "2.0", "id": 0, "method": "initialize",
                                     "params": {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": "formtxt", "version": config.VERSION}}}).get("serverInfo")
    _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
    return proc


def _call(method: str, params: dict) -> dict:
    with _lock:
        proc = _process()
        mid = _held["next"]
        _held["next"] = mid + 1
        return _ask(proc, mid, {"jsonrpc": "2.0", "id": mid, "method": method, "params": params})


def status() -> dict:
    if not program():
        return {"available": False, "said": "FormSlot is not in this build.", "tools": []}
    try:
        tools = _call("tools/list", {}).get("tools") or []
    except (FormSlotError, OSError) as exc:
        return {"available": False, "said": f"FormSlot did not start: {exc}", "tools": []}
    return {"available": True, "server": _held.get("server"), "said": "",
            "tools": [{"name": t.get("name"), "description": t.get("description", "")} for t in tools if isinstance(t, dict)]}


def call(name: str, args: dict) -> dict:
    return _call("tools/call", {"name": name, "arguments": args})


def stop() -> None:
    proc = _held.pop("proc", None)
    if proc is not None and proc.poll() is None:
        proc.terminate()


atexit.register(stop)

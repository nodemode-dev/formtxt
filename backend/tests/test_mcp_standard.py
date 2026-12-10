import importlib
import json
import os
import re
import sqlite3
import stat
import sys
import threading
import time

import pytest

from conftest import ENGINE_PORT, REPO

LOOPBACK = {"host": f"127.0.0.1:{ENGINE_PORT}"}
COMMAND = {"id": "format.bold", "label": "Bold", "group": "Format",
           "params": [{"name": n, "type": "string", "description": n} for n in ("text", "password", "sql", "options")]
           + [{"name": "path", "type": "string", "description": "file", "path": True}]}
HELLO = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "probe-agent"}}}


def rpc(name, arguments, call_id=2):
    return {"jsonrpc": "2.0", "id": call_id, "method": "tools/call", "params": {"name": name, "arguments": arguments}}


@pytest.fixture()
def agent_headers(client):
    from app.core import agent_key, config

    token = agent_key.read(config.data_dir())
    assert token
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def as_agent(agent_headers):
    from app.core import window_key

    return {window_key.HEADER: "", **agent_headers}


@pytest.fixture(autouse=True)
def fresh_consent():
    from app.routers import mcp

    held = [getattr(mcp, name, None) for name in ("_declined", "ALWAYS_TOOLS")]
    for kept in held:
        if isinstance(kept, (dict, set)):
            kept.clear()
    yield
    for kept in held:
        if isinstance(kept, (dict, set)):
            kept.clear()


def test_mcp_needs_the_agent_key(bare):
    from app.core import window_key

    r = bare.post("/mcp", json=HELLO)
    assert r.status_code == 403 and r.json()["detail"] == window_key.AGENT_REFUSED


def test_the_agent_key_opens_mcp_the_catalogue_and_reports_only(bare, agent_headers):
    assert bare.post("/mcp", json=HELLO, headers=agent_headers).status_code == 200
    assert bare.get("/api/commands", headers=agent_headers).status_code == 200
    report = bare.post("/api/reports/run", json={"template": "d_missing", "data": {"records": [{"a": "1"}]}}, headers=agent_headers)
    assert report.status_code != 403 or "window can do this" not in report.json()["detail"]
    for method, path in (("GET", "/api/settings"), ("POST", "/api/settings"), ("GET", "/api/documents"), ("POST", "/api/commands/format.bold"),
                         ("POST", "/api/window/tickets"), ("GET", "/api/collab/links"), ("POST", "/api/data/sqlite")):
        assert bare.request(method, path, headers=agent_headers, json={}).status_code == 403, (method, path)


def test_api_gets_need_the_window(app, bare):
    from app.core import window_key

    loose = []
    for path, ops in app.openapi()["paths"].items():
        if "get" not in ops or not path.startswith("/api") or path in window_key.OPEN or path.startswith("/api/published/"):
            continue
        r = bare.get(re.sub(r"\{[^}]+\}", "zz1", path))
        if r.status_code != 403:
            loose.append(f"{path} {r.status_code}")
    assert loose == []
    for path in ("/api/health", "/api/version"):
        assert bare.get(path).status_code == 200


def test_the_agent_key_file_is_private_and_only_its_digest_is_kept(client):
    from app.core import agent_key, config, window_key

    path = agent_key.path_in(config.data_dir())
    token = path.read_text(encoding="utf-8").strip()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert agent_key.valid(token) and not agent_key.valid(token + "x") and not agent_key.valid(window_key.KEY)
    assert token not in json.dumps({k: (v.hex() if isinstance(v, bytes) else str(v)) for k, v in agent_key._STATE.items()})


@pytest.fixture()
def claimable(monkeypatch):
    from app.core import window_key

    monkeypatch.setattr(window_key, "CLAIM_CODE", "launcher-code-for-tests-0001")
    monkeypatch.setitem(window_key.STATE, "claimed", False)
    monkeypatch.setitem(window_key.STATE, "secondClaim", False)
    monkeypatch.setenv(window_key.CLAIM_PRINT_ENV, "1")
    monkeypatch.delenv(window_key.STDOUT_ENV, raising=False)
    return "launcher-code-for-tests-0001"


def test_no_first_come_claim(bare, claimable):
    from app.core import window_key

    assert bare.post("/api/window/key").status_code in (403, 404)
    assert bare.post("/api/window/key", json={"code": "wrong-code-wrong-code"}).status_code == 403
    assert window_key.STATE["claimed"] is False


def test_the_claim_takes_the_launchers_code_once(bare, claimable):
    from app.core import window_key

    first = bare.post("/api/window/key", json={"code": claimable})
    assert first.status_code == 200 and window_key.valid(first.json()["key"])
    assert bare.post("/api/window/key", json={"code": claimable}).status_code == 409


def test_no_terminal_means_no_claim(bare, claimable, monkeypatch):
    from app.core import window_key

    monkeypatch.delenv(window_key.CLAIM_PRINT_ENV)
    monkeypatch.setattr(sys, "stderr", open(os.devnull, "w"))
    assert bare.post("/api/window/key", json={"code": claimable}).status_code == 404


def test_announce_prints_only_when_it_may(claimable, monkeypatch, capsys):
    from app.core import window_key

    assert window_key.announce("http://localhost:5210")
    assert f"#claim={claimable}" in capsys.readouterr().err
    monkeypatch.delenv(window_key.CLAIM_PRINT_ENV)
    monkeypatch.setattr(sys, "stderr", open(os.devnull, "w"))
    assert not window_key.announce("http://localhost:5210")


def test_the_claim_code_leaves_the_environment():
    from app.core import window_key

    assert window_key.CLAIM_ENV not in os.environ


def test_a_reload_keeps_the_window_and_the_claim_closed(tmp_path, claimable, monkeypatch):
    from app.core import window_key

    monkeypatch.setattr(window_key, "_CLAIM_GIVEN", claimable)
    monkeypatch.setitem(window_key._SESSION, "path", tmp_path / window_key.SESSION_FILE)
    held = dict(window_key._DIGESTS)
    try:
        key = window_key.claim(claimable)
        record = (tmp_path / window_key.SESSION_FILE).read_text(encoding="utf-8")
        assert key and key not in record and stat.S_IMODE((tmp_path / window_key.SESSION_FILE).stat().st_mode) == 0o600
        window_key._DIGESTS["key"] = b"\0" * 32
        window_key.STATE["claimed"] = False
        assert window_key.restore(tmp_path) and window_key.STATE["claimed"] and window_key.valid(key)
    finally:
        window_key._DIGESTS.update(held)


def test_a_planted_session_record_restores_nothing(tmp_path, claimable, monkeypatch):
    import hashlib

    from app.core import window_key

    monkeypatch.setattr(window_key, "_CLAIM_GIVEN", claimable)
    held = dict(window_key._DIGESTS)
    planted = hashlib.sha256(b"planted-key").hexdigest()
    target = tmp_path / window_key.SESSION_FILE
    try:
        for record in ({"code": hashlib.sha256(claimable.encode()).hexdigest(), "key": planted},
                       {"key": planted, "mac": "0" * 64}):
            target.write_text(json.dumps(record), encoding="utf-8")
            target.chmod(0o600)
            window_key.STATE["claimed"] = False
            assert not window_key.restore(tmp_path) and not window_key.valid("planted-key")
        window_key._SESSION["path"] = target
        key = window_key.claim(claimable)
        assert "code" not in json.loads(target.read_text(encoding="utf-8"))
        target.chmod(0o644)
        window_key.STATE["claimed"] = False
        assert not window_key.restore(tmp_path)
        target.chmod(0o600)
        monkeypatch.setattr(window_key, "_CLAIM_GIVEN", "")
        assert not window_key.restore(tmp_path) and key
    finally:
        window_key._DIGESTS.update(held)


def test_a_signed_url_opens_one_element_read_for_its_path_and_query(bare, client):
    from app.core import window_key

    doc = client.post("/api/documents", json={"title": "Signed"}).json()["id"]
    path = f"/api/documents/{doc}/thumb.svg"
    assert bare.get(path, params={"v": "1"}).status_code == 403
    assert bare.post("/api/window/tickets").status_code == 403
    assert client.post("/api/window/tickets").json()["key"] == window_key.ticket_key()
    exp = (int(time.time()) // window_key.TICKET_STEP + 2) * window_key.TICKET_STEP
    sig = window_key.sign(path, exp, "v=1")
    assert bare.get(path, params={"v": "1", "ftx": exp, "fts": sig}).status_code == 200
    assert bare.get(path, params={"v": "2", "ftx": exp, "fts": sig}).status_code == 403
    assert bare.get(f"/api/documents/{doc}/download", params={"v": "1", "ftx": exp, "fts": sig}).status_code == 403
    old = int(time.time()) - 5
    assert bare.get(path, params={"v": "1", "ftx": old, "fts": window_key.sign(path, old, "v=1")}).status_code == 403
    assert bare.get(path, params={"v": "1", "ftx": exp, "fts": "\u00e9"}).status_code == 403
    assert bare.get("/api/settings", params={"ftx": exp, "fts": window_key.sign("/api/settings", exp)}).status_code == 403


def test_every_tool_has_a_title_and_four_boolean_hints():
    from app.routers import mcp

    for tool in mcp.TOOLS:
        hints = tool["annotations"]
        assert tool["title"] and tool["title"] != tool["name"] and hints["title"] == tool["title"]
        assert all(isinstance(hints[h], bool) for h in mcp.HINTS)
        assert not (hints["readOnlyHint"] and hints["destructiveHint"])
        assert tool["inputSchema"]["additionalProperties"] is False
    run = next(t for t in mcp.TOOLS if t["name"] == "run_command")["annotations"]
    assert run["destructiveHint"] and run["openWorldHint"] and not run["readOnlyHint"]


def test_the_tool_helper_refuses_bad_declarations():
    from app.routers import mcp

    with pytest.raises(ValueError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=True, destructiveHint=True, idempotentHint=True, openWorldHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=1, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    with pytest.raises(ValueError):
        mcp._tool("x", "x", "d", {}, readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=True, destructiveHint=False, idempotentHint=True)


def test_unknown_and_wrong_typed_arguments_name_what_the_tool_takes(client):
    out = client.post("/mcp", json=rpc("describe_command", {"id": "a", "extra": 1})).json()["result"]
    assert out["isError"] and "extra" in out["content"][0]["text"] and "id (string, required)" in out["content"][0]["text"]
    out = client.post("/mcp", json=rpc("list_commands", {"text": 5})).json()["result"]
    assert out["isError"] and "text must be a string" in out["content"][0]["text"]


@pytest.fixture()
def window(client, monkeypatch):
    from app.core import window_key
    from app.routers import commands
    from app.services import agents, bridge

    monkeypatch.setitem(commands._state, "commands", [COMMAND])
    agents.set_allowed(False)
    with client.websocket_connect("/api/live", headers=LOOPBACK) as ws:
        ws.send_text(json.dumps({"type": "key", "key": window_key.KEY}))
        for _ in range(50):
            if bridge.connected():
                break
            client.get("/api/health")
        yield ws
    agents.set_allowed(False)


def session(client, name="probe-agent"):
    hello = {**HELLO, "params": {**HELLO["params"], "clientInfo": {"name": name}}}
    return {"mcp-session-id": client.post("/mcp", json=hello).headers["mcp-session-id"]}


def ask(client, ws, headers, params, answer):
    box = {}
    worker = threading.Thread(target=lambda: box.update(out=client.post("/mcp", json=rpc("run_command", {"id": "format.bold", "params": params}), headers=headers).json()["result"]))
    worker.start()
    question = ws.receive_json()
    ws.send_json({"t": "result", "id": question["id"], "ok": True, "result": answer})
    ws.receive_json()
    if answer.get("allowed"):
        run = ws.receive_json()
        ws.send_json({"t": "result", "id": run["id"], "ok": True, "result": {"ran": True}})
    worker.join(20)
    return question["params"], box["out"]


def test_run_command_never_offers_always_and_always_does_not_stick(client, window):
    from app.services import agents

    headers = session(client)
    asked, out = ask(client, window, headers, {}, {"allowed": True})
    assert asked["answers"] == ["deny", "once"] and not out["isError"] and agents.allowed() is False
    again, out = ask(client, window, headers, {}, {"allowed": True, "once": True})
    assert again["answers"] == ["deny", "once"] and not out["isError"]


def test_the_question_shows_every_argument_in_full_with_control_characters_escaped(client, window):
    text = "x" * 3000 + "\u202e\u2028 end"
    asked, _ = ask(client, window, session(client), {"text": text, "password": "hunter2"}, {"allowed": False})
    assert "x" * 3000 in asked["what"] and "\\u{202E}" in asked["what"] and "\\u{2028}" in asked["what"]
    assert "\u202e" not in asked["what"] and "hunter2" not in asked["what"] and "format.bold" in asked["what"]


def test_the_agent_is_labelled_as_an_outside_agent(client, window):
    from app.services import agents

    asked, _ = ask(client, window, session(client, agents.INAPP_CLIENT + "\u200b"), {}, {"allowed": False})
    assert asked["agent"].startswith("Outside agent: ") and "\\u{200B}" in asked["agent"]


def test_arguments_too_long_to_show_are_refused(client, window):
    out = client.post("/mcp", json=rpc("run_command", {"id": "format.bold", "params": {"text": "y" * 30_000}}), headers=session(client)).json()["result"]
    assert out["isError"] and "too long" in out["content"][0]["text"]


def test_path_params_and_undeclared_params_are_refused_before_any_question(client, window, monkeypatch):
    from app.services import agents

    monkeypatch.setattr(agents, "allowed", lambda: True)
    headers = session(client)
    for params in ({"path": "/etc/hosts"}, {"db": "orders.db"}, {"workbook": "x"}):
        out = client.post("/mcp", json=rpc("run_command", {"id": "format.bold", "params": params}), headers=headers).json()["result"]
        assert out["isError"] and "does not take" in out["content"][0]["text"] and "text, password, sql, options" in out["content"][0]["text"]
    for params in ({"options": "/etc/hosts"}, {"text": "~/secrets"}, {"sql": "a/../../b"}, {"text": "C:\\x"}, {"text": "file:///etc/hosts"}, {"text": "\\\\server\\share"}):
        out = client.post("/mcp", json=rpc("run_command", {"id": "format.bold", "params": params}), headers=headers).json()["result"]
        assert out["isError"] and "looks like" in out["content"][0]["text"], params


def test_a_command_that_declares_no_params_takes_none(client, window, monkeypatch):
    from app.routers import commands
    from app.services import agents

    monkeypatch.setitem(commands._state, "commands", [{"id": "format.bold", "label": "Bold", "group": "Format"}])
    monkeypatch.setattr(agents, "allowed", lambda: True)
    out = client.post("/mcp", json=rpc("run_command", {"id": "format.bold", "params": {"name": "x"}}), headers=session(client)).json()["result"]
    assert out["isError"] and "no params" in out["content"][0]["text"]


def test_the_saved_switch_does_not_skip_the_question_for_run_command(client, window):
    from app.services import agents

    agents.set_allowed(True)
    asked, out = ask(client, window, session(client), {}, {"allowed": False})
    assert asked["tool"] == "run_command" and asked["answers"] == ["deny", "once"] and out["isError"]


def test_the_saved_switch_still_covers_an_ordinary_tool(monkeypatch):
    import asyncio

    from app.routers import mcp
    from app.services import agents

    monkeypatch.setattr(agents, "allowed", lambda: True)
    monkeypatch.setattr(mcp.bridge, "connected", lambda: False)
    assert asyncio.run(mcp.consent(False, {"tool": "ordinary_tool", "what": "x"})) is None
    for tool in ("run_command", "report"):
        assert asyncio.run(mcp.consent(False, {"tool": tool, "what": "x"})) == mcp.NO_WINDOW, tool


def test_a_report_from_an_agent_is_asked_even_when_agents_are_allowed(client, window, as_agent):
    from app.services import agents

    agents.set_allowed(True)
    asked, reply = report_question(client, window, {"template": "d_missing", "data": {"records": [{"a": "1"}]}}, {"allowed": False}, as_agent)
    assert asked["tool"] == "report" and asked["answers"] == ["deny", "once"] and reply.status_code == 403


def test_questions_wait_at_most_ninety_seconds_and_four_at_a_time():
    from app.routers import mcp

    assert mcp.CONSENT_SECONDS == 90 and mcp.MAX_WAITING == 4


def orders(tmp_path):
    db = tmp_path / "orders.db"
    with sqlite3.connect(db) as con:
        con.execute("create table t (a text)")
        con.execute("insert into t values ('1')")
    return db


def report_question(client, ws, body, answer, headers=None):
    box = {}
    worker = threading.Thread(target=lambda: box.update(reply=client.post("/api/reports/run", json=body, headers=headers or {})))
    worker.start()
    question = ws.receive_json()
    ws.send_json({"t": "result", "id": question["id"], "ok": True, "result": answer})
    worker.join(30)
    return question["params"], box["reply"]


def test_the_report_question_shows_the_final_file_and_every_argument(client, window, tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (tmp_path / "via").symlink_to(real, target_is_directory=True)
    db = orders(tmp_path)
    body = {"template": "d_missing", "data": {"path": str(db), "sql": "select a from t"}, "out": str(tmp_path / "via" / "r.pdf")}
    asked, reply = report_question(client, window, body, {"allowed": False})
    final = str(real.resolve() / "r.pdf")
    assert asked["file"] == final and final in asked["what"] and "select a from t" in asked["what"] and str(db.resolve()) in asked["what"]
    assert asked["answers"] == ["deny", "once"] and reply.status_code == 403


def test_an_overwrite_is_asked_every_time_even_when_agents_are_allowed(client, window, tmp_path, as_agent):
    from app.services import agents

    agents.set_allowed(True)
    out = tmp_path / "r.pdf"
    out.write_bytes(b"keep")
    body = {"template": "d_missing", "data": {"records": [{"a": "1"}]}, "out": str(out), "overwrite": True}
    asked, reply = report_question(client, window, body, {"allowed": False}, as_agent)
    assert "replace the file" in asked["what"] and asked["answers"] == ["deny", "once"]
    assert reply.status_code == 403 and out.read_bytes() == b"keep"


def test_report_out_must_be_a_full_path_to_a_plain_single_named_file(client, tmp_path, monkeypatch):
    from app.services import agents

    monkeypatch.setattr(agents, "allowed", lambda: True)
    records = {"records": [{"a": "1"}]}
    for out in ("r.pdf", "~/r.pdf", str(tmp_path) + "/"):
        assert client.post("/api/reports/run", json={"template": "d_missing", "data": records, "out": out}).status_code == 422, out
    kept = tmp_path / "kept.pdf"
    kept.write_bytes(b"kept")
    os.link(kept, tmp_path / "twin.pdf")
    r = client.post("/api/reports/run", json={"template": "d_missing", "data": records, "out": str(tmp_path / "twin.pdf"), "overwrite": True})
    assert r.status_code == 409 and "hard links" in r.json()["detail"] and kept.read_bytes() == b"kept"
    assert client.post("/api/reports/run", json={"template": "d_missing", "data": {"path": "orders.db", "sql": "select 1"}}).status_code == 422


def test_the_report_writer_never_follows_a_link_swapped_in(tmp_path):
    from fastapi import HTTPException

    from app.routers import reports

    kept = tmp_path / "kept.pdf"
    kept.write_bytes(b"kept")
    (tmp_path / "r.pdf").symlink_to(kept)
    pinned = reports._folder_id(tmp_path / "r.pdf")
    for overwrite in (False, True):
        with pytest.raises(HTTPException):
            reports._write(tmp_path / "r.pdf", b"new", overwrite, pinned)
    assert kept.read_bytes() == b"kept"


def test_the_report_writer_refuses_a_folder_swapped_after_the_question(tmp_path):
    from fastapi import HTTPException

    from app.routers import reports

    first, second = tmp_path / "first", tmp_path / "second"
    first.mkdir()
    second.mkdir()
    pinned = reports._folder_id(first / "r.pdf")
    with pytest.raises(HTTPException) as refused:
        reports._write(second / "r.pdf", b"new", False, pinned)
    assert refused.value.status_code == 409 and not (second / "r.pdf").exists()


def test_report_paths_with_spaces_around_or_dot_dot_parts_are_refused(client, tmp_path, monkeypatch):
    from app.services import agents

    monkeypatch.setattr(agents, "allowed", lambda: True)
    records = {"records": [{"a": "1"}]}
    for out in (f" {tmp_path}/r.pdf", f"{tmp_path}/r.pdf ", f"{tmp_path}/x/../r.pdf"):
        assert client.post("/api/reports/run", json={"template": "d_missing", "data": records, "out": out}).status_code == 422, out
    db = orders(tmp_path)
    os.link(db, tmp_path / "twin.db")
    assert client.post("/api/reports/run", json={"template": "d_missing", "data": {"path": str(db), "sql": "select a from t"}}).status_code == 422


def test_an_agents_report_that_reads_or_writes_a_file_is_asked_even_when_agents_are_allowed(client, window, tmp_path, as_agent):
    from app.services import agents

    agents.set_allowed(True)
    db = orders(tmp_path)
    body = {"template": "d_missing", "data": {"path": str(db), "sql": "select a from t"}}
    asked, reply = report_question(client, window, body, {"allowed": False}, as_agent)
    assert str(db.resolve()) in asked["what"] and asked["answers"] == ["deny", "once"] and reply.status_code == 403


def test_secret_names_follow_the_family_rule_and_show_a_fingerprint():
    from app.routers import mcp

    for name in ("password", "db_password", "accessKey", "api-key", "AuthHeader", "signing_key", "bearerToken"):
        assert mcp.is_secret_name(name), name
    for name in ("key", "keyboard", "author", "text", "monkey"):
        assert not mcp.is_secret_name(name), name
    shown = mcp.describe_args({"accessKey": {"nested": "hunter2"}, "options": {"token": "kept visible"}})
    assert "hunter2" not in shown and "sha256" in shown and "kept visible" in shown


def test_opener_prefixes_are_refused_as_paths():
    from app.routers import mcp

    for value in ("pipe:cat", "data:text/plain,x", "concat:a|b", "subfile,,start,0,end,0,,:x", "FILE:x"):
        assert mcp._looks_like_path(value), value
    for value in ("Hello, world", "Note: read this", "https://example.com"):
        assert not mcp._looks_like_path(value), value


def test_the_stdio_bridge_cli_and_report_runner_send_the_agent_key(tmp_path, monkeypatch):
    monkeypatch.setenv("FORMTXT_DATA_DIR", str(tmp_path))
    (tmp_path / "mcp-agent.key").write_text("agent-token-for-tests\n", encoding="utf-8")
    sys.path.insert(0, str(REPO / "setup"))
    try:
        bridge = importlib.import_module("mcp_stdio")
        assert bridge.agent_headers() == {"Authorization": "Bearer agent-token-for-tests"}
        for name in ("catalogue", "report"):
            assert importlib.import_module(name).agent_headers is bridge.agent_headers
    finally:
        sys.path.remove(str(REPO / "setup"))
    for name in (".mcp.json", ".cursor/mcp.json", ".codex/config.toml", ".claude-plugin/plugin.json"):
        if (REPO / name).exists():
            assert "agent-token" not in (REPO / name).read_text(encoding="utf-8")

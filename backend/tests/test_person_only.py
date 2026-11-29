import base64
import json
import re

from conftest import REPO


def _addin(prefixes):
    body = {"id": "prefix-check", "name": "Prefix check", "permissions": ["commands"], "commandPrefixes": prefixes, "script": "await ft.run('format.bold');"}
    return {"filename": "add-in.json", "data": base64.b64encode(json.dumps(body).encode()).decode()}


def test_a_step_macro_cannot_hold_a_command_only_the_person_runs(client):
    for cmd in ("cloud.set", "Cloud.Set", "view.newTerminal", "terminal.open", "password.set", "password.remove", "agent.chat"):
        made = client.post("/api/collab/macros", json={"name": "Held", "kind": "steps", "steps": [{"cmd": "format.bold", "params": {}}, {"cmd": cmd, "params": {}}]})
        assert made.status_code == 422, (cmd, made.text)
    kept = client.post("/api/collab/macros", json={"name": "Plain", "kind": "steps", "steps": [{"cmd": "format.bold", "params": {}}, {"cmd": "password.status", "params": {}}]})
    assert kept.status_code == 200, kept.text
    changed = client.put(f"/api/collab/macros/{kept.json()['id']}", json={"steps": [{"cmd": "cloud.set", "params": {}}]})
    assert changed.status_code == 422


def test_add_in_command_prefixes_cannot_reach_a_command_only_the_person_runs(client):
    for prefixes in (["cloud."], ["c"], ["v"], ["view."], ["password."], ["Terminal."], ["agent"]):
        assert client.post("/api/collab/addins/install", json=_addin(prefixes)).status_code == 422, prefixes
    made = client.post("/api/collab/addins/install", json=_addin(["format.", "table."]))
    assert made.status_code == 200, made.text
    assert client.delete("/api/collab/addins/prefix-check").status_code == 200


def test_outside_agents_are_refused_password_changes_but_can_read_the_status():
    from app.routers import mcp

    assert mcp.window_only("password.set") and mcp.window_only("password.remove")
    assert not mcp.window_only("password.status")


def test_the_window_and_the_engine_hold_the_same_person_only_list():
    from app.services import person_only

    text = (REPO / "frontend" / "src" / "automation" / "person-only.ts").read_text(encoding="utf-8")
    listed = re.search(r"PERSON_ONLY = \[([^\]]*)\]", text).group(1)
    assert tuple(re.findall(r"'([^']+)'", listed)) == person_only.PERSON_ONLY

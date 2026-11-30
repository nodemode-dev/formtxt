import importlib.util
import sys

import pytest

from conftest import REPO

NOTICES = REPO / "THIRD-PARTY-NOTICES.txt"


@pytest.fixture
def notices(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO / "setup"))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    spec = importlib.util.spec_from_file_location("checked_notices", REPO / "setup" / "notices.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_engine_serves_the_third_party_notices(client):
    res = client.get("/api/notices")
    assert res.status_code == 200 and res.headers["content-type"].startswith("text/plain")
    for line in ("runtime: python ", "python: fastapi 0.141.1", "python: pyinstaller 6.22.3", "npm: prosemirror-model ", "crate: tauri ",
                 "data: hunspell-en ", "data: font-lora "):
        assert line in res.text


def test_missing_notices_are_reported_not_invented(client, tmp_path, monkeypatch):
    from app.core import config

    monkeypatch.setattr(config, "notices_path", lambda: tmp_path / "none.txt")
    assert client.get("/api/notices").status_code == 404


def test_the_notices_cover_everything_that_ships(notices):
    assert notices.check() == []


def test_the_check_names_a_component_with_no_notice(notices, tmp_path, monkeypatch):
    kept = [s for s in notices.parse(NOTICES.read_text(encoding="utf-8")) if not (s.kind == "crate" and s.name == "tauri")
            and not (s.kind == "npm" and s.name == "prosemirror-model") and not (s.kind == "python" and s.name == "lxml")]
    copy = tmp_path / "notices.txt"
    copy.write_text(notices.render(kept), encoding="utf-8")
    monkeypatch.setattr(notices, "OUT", str(copy))
    said = notices.check()
    assert any(p.startswith("crate tauri ") and p.endswith("ships but has no notice") for p in said)
    assert any(p.startswith("npm prosemirror-model ") for p in said)
    assert "python lxml 6.1.3 is pinned but the notices list None" in said


def test_the_check_names_a_licence_text_that_changed(notices, tmp_path, monkeypatch):
    sections = notices.parse(NOTICES.read_text(encoding="utf-8"))
    for s in sections:
        if s.kind == "data" and s.name == "font-lora":
            s.files = [(name, body + "edited\n") for name, body in s.files]
    copy = tmp_path / "notices.txt"
    copy.write_text(notices.render(sections), encoding="utf-8")
    monkeypatch.setattr(notices, "OUT", str(copy))
    assert notices.check() == ["data font-lora: frontend/public/fonts/full/lora/OFL.txt differs from the text in the notices"]


def test_the_notices_read_back_as_they_were_written(notices):
    text = NOTICES.read_text(encoding="utf-8")
    assert notices.render(notices.parse(text)) == text


def test_every_crate_carries_its_licence_text_or_says_why_not(notices):
    for s in notices.parse(NOTICES.read_text(encoding="utf-8")):
        if s.kind == "crate":
            assert s.files or s.note, s.name
            assert s.licence and s.source, s.name

import sys

from app.core import config
from app.services import claude_code, terminal


class Spawned:
    def __init__(self, cwd):
        self.cwd = cwd


def test_run_from_source_the_agents_work_in_the_repository(monkeypatch):
    monkeypatch.delattr(sys, "frozen", raising=False)
    assert config.work_dir() == config.REPO_DIR


def test_the_packaged_app_starts_chat_and_terminals_in_the_data_folder_not_its_own_install_folder(monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert config.work_dir() == config.data_dir()
    assert "edit the files" not in claude_code.APP_NOTE and "repository" not in claude_code.APP_NOTE
    seen = []
    monkeypatch.setattr(terminal, "_spawn", lambda where, *rest: seen.append(where) or Spawned(where))
    monkeypatch.setattr(terminal.threading, "Thread", lambda *a, **k: type("Idle", (), {"start": lambda self: None})())
    session = terminal.open_session()
    try:
        assert seen == [str(config.data_dir())] and session.cwd == str(config.data_dir())
    finally:
        terminal.SESSIONS.pop(session.id, None)

from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from app.services import agent_lookup

SHIM_TARGET = re.compile(r'"%~?dp0%?\\?([^"%]+?\.(?:js|cjs|mjs|exe))"\s*%\*', re.IGNORECASE)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
CMD_SPECIAL = set('&|<>^()!')
MAX_SHIM = 64 * 1024


class UnsafeArgument(OSError):
    pass


def _shim(path: str) -> bool:
    return path.lower().endswith((".cmd", ".bat"))


def shim_target(path: str, env: dict | None = None) -> list[str] | None:
    shim = Path(path)
    try:
        text = shim.read_bytes()[:MAX_SHIM].decode("utf-8", "replace")
    except OSError:
        return None
    found = SHIM_TARGET.findall(text)
    if not found:
        return None
    target = (shim.parent / found[-1].replace("\\", os.sep)).resolve()
    if not target.is_file():
        return None
    if target.suffix.lower() == ".exe":
        return [str(target)]
    beside = shim.parent / "node.exe"
    env = os.environ if env is None else env
    node = str(beside) if beside.is_file() else shutil.which("node", path=env.get("PATH"))
    return [node, str(target)] if node else None


def _quoted(word: str) -> bool:
    return not word or " " in word or "\t" in word


def check_cmd_words(words: list[str]) -> None:
    lead = bool(words) and _quoted(words[0])
    for at, word in enumerate(words):
        if CONTROL.search(word):
            raise UnsafeArgument("A program started through the Windows command interpreter cannot take a line break or control character in its arguments.")
        if "%" in word or '"' in word:
            raise UnsafeArgument("A program started through the Windows command interpreter cannot take % or a double quote in its arguments.")
        if not _quoted(word) and CMD_SPECIAL.intersection(word):
            raise UnsafeArgument("A program started through the Windows command interpreter cannot take & | < > ^ ( ) or ! in an argument without a space.")
        if at and lead and _quoted(word):
            raise UnsafeArgument("A program in a folder with a space in its name, started through the Windows command interpreter, cannot take an empty argument or one with a space.")


def start_argv(cmd: list, env: dict | None = None, platform: str | None = None) -> list[str]:
    words = [str(c) for c in cmd]
    if words and agent_lookup.windows(platform) and _shim(words[0]):
        direct = shim_target(words[0], env)
        if direct:
            return [*direct, *words[1:]]
        check_cmd_words(words)
    return agent_lookup.start_argv(words, env, platform)

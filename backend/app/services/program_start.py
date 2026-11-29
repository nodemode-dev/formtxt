from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from app.services import agent_lookup

SHIM_TARGET = re.compile(r'"%~?dp0%?\\?([^"%]+?\.(?:js|cjs|mjs|exe))"\s*%\*', re.IGNORECASE)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
CMD_ARG_SPECIAL = frozenset('&|<>^()!%"')
CMD_PATH_SPECIAL = frozenset('&|<>^!%"')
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


REFUSED = "A program started through the Windows command interpreter cannot take & | < > ^ ( ) ! % or a double quote, a line break or another control character in an argument. Pass long text through standard input or a file if the program supports it."
PATH_REFUSED = "A program started through the Windows command interpreter cannot have & | < > ^ ! % a double quote or a control character in its path."
SPACED = "A program in a folder with a space in its name, started through the Windows command interpreter, cannot take an empty argument or one with a space. Pass long text through standard input or a file if the program supports it."


def check_cmd_words(words: list[str]) -> None:
    if not words:
        return
    program, args = words[0], words[1:]
    if CONTROL.search(program) or CMD_PATH_SPECIAL.intersection(program):
        raise UnsafeArgument(PATH_REFUSED)
    for word in args:
        if CONTROL.search(word) or CMD_ARG_SPECIAL.intersection(word):
            raise UnsafeArgument(REFUSED)
    if _quoted(program) and any(_quoted(word) for word in args):
        raise UnsafeArgument(SPACED)


def start_argv(cmd: list, env: dict | None = None, platform: str | None = None) -> list[str]:
    words = [str(c) for c in cmd]
    if words and agent_lookup.windows(platform) and _shim(words[0]):
        direct = shim_target(words[0], env)
        if direct:
            return [*direct, *words[1:]]
        check_cmd_words(words)
    return agent_lookup.start_argv(words, env, platform)

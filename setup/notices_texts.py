import os
import re
from typing import Dict, List, Optional, Tuple

TEXTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "licence_texts")
SOURCE = "SOURCE.txt"
URL_LINE = re.compile(r"^\s+\S+: (https?://\S+)$")
WHAT = {"crate": "published crate", "python": "distribution", "npm": "published package"}


def folder(kind: str, name: str, version: str, root: str = TEXTS) -> str:
    return os.path.join(root, kind, f"{name}-{version}")


def available(root: str = TEXTS) -> List[Tuple[str, str]]:
    found = []
    for kind in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        base = os.path.join(root, kind)
        if os.path.isdir(base):
            found += [(kind, entry) for entry in sorted(os.listdir(base)) if os.path.isdir(os.path.join(base, entry))]
    return found


def texts(kind: str, name: str, version: str, root: str = TEXTS) -> Optional[Tuple[List[Tuple[str, str]], str]]:
    path = folder(kind, name, version, root)
    source = os.path.join(path, SOURCE)
    if not os.path.isfile(source):
        return None
    files = []
    for base in sorted(os.listdir(path)):
        if base != SOURCE and os.path.isfile(os.path.join(path, base)):
            with open(os.path.join(path, base), encoding="utf-8", errors="replace") as handle:
                files.append((base, handle.read()))
    if not files:
        raise ValueError(f"{os.path.relpath(path, root)} has a {SOURCE} but no licence file")
    with open(source, encoding="utf-8") as handle:
        return files, _note(kind, name, version, handle.read())


def _note(kind: str, name: str, version: str, source: str) -> str:
    urls = [match.group(1) for match in (URL_LINE.match(line) for line in source.splitlines()) if match]
    if not urls:
        raise ValueError(f"{kind}/{name}-{version}/{SOURCE} names no source file")
    kept = f"setup/licence_texts/{kind}/{name}-{version}"
    what = WHAT.get(kind, "package")
    first = source.splitlines()[0].strip()
    if first.lower().startswith("reconstructed"):
        return (f"The {what} carries no licence file and none exists upstream; the text below ({kept}) is "
                f"{first}: {', '.join(urls)}.")
    return f"The {what} carries no licence file; the text below ({kept}) is the upstream file: {', '.join(urls)}."


def problems(listed: Dict[Tuple[str, str, str], List[Tuple[str, str]]], root: str = TEXTS) -> List[str]:
    said = []
    for kind, entry in available(root):
        matches = [key for key in listed if key[0] == kind and f"{key[1]}-{key[2]}" == entry]
        if not matches:
            said.append(f"setup/licence_texts/{kind}/{entry} is kept but no notice lists that package")
            continue
        kept = texts(*matches[0], root=root)
        have = dict(listed[matches[0]])
        for base, body in kept[0] if kept else []:
            if have.get(base) != body.rstrip("\n") + "\n":
                said.append(f"{kind} {matches[0][1]} {matches[0][2]}: setup/licence_texts {base} differs from the text in the notices")
    return said

import copy
import os
import threading
import time
from pathlib import Path

from app.core import config
from app.core.ids import is_id, new_id
from app.services import model, versions, versions_vault as package

EXT = ".ftxt"
_lock = threading.RLock()


class NotFound(LookupError):
    pass


class Conflict(Exception):
    pass


class Stale(Exception):
    def __init__(self, doc_id: str, writers: list[dict] | None) -> None:
        super().__init__(doc_id)
        self.writers = writers


WRITERS_KEPT = 200
_writers: dict[str, list[tuple[float, str]]] = {}


def _writers_since(doc_id: str, base: float) -> list[dict] | None:
    rows = _writers.get(doc_id) or []
    at = next((i for i, row in enumerate(rows) if row[0] == base), None)
    return None if at is None else [{"window": window, "at": when} for when, window in rows[at + 1:]]


def _note_writer(doc_id: str, was: float | None, now: float, window: str) -> None:
    rows = _writers.setdefault(doc_id, [])
    if was is not None and (not rows or rows[-1][0] != was):
        rows[:] = [(was, "")]
    rows.append((now, window))
    del rows[:-WRITERS_KEPT]


def _path(doc_id: str, folder: Path | None = None) -> Path:
    if not is_id(doc_id, "d_"):
        raise NotFound(doc_id)
    return (folder or config.documents_dir()) / f"{doc_id}{EXT}"


def _write(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(EXT + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def create(title: str = "", author: str = "", size: str = "letter") -> dict:
    doc = model.new_document(title or "Untitled document", author, size)
    with _lock:
        _write(_path(doc["id"]), package.pack(doc))
    return doc


def load(doc_id: str) -> tuple[dict, dict[str, bytes]]:
    path = _path(doc_id)
    if not path.is_file():
        raise NotFound(doc_id)
    return package.unpack(path.read_bytes())


def raw(doc_id: str) -> bytes:
    path = _path(doc_id)
    if not path.is_file():
        raise NotFound(doc_id)
    return path.read_bytes()


def save(doc: dict, media: dict[str, bytes] | None = None, base: float = 0.0, window: str = "") -> dict:
    model.validate(doc)
    path = _path(doc["id"])
    with _lock:
        if not path.is_file() and _path(doc["id"], config.trash_dir()).is_file():
            raise Conflict(doc["id"])
        kept, was = media, None
        if path.is_file() and (kept is None or base):
            stored, held = package.unpack(path.read_bytes())
            was = (stored.get("meta") or {}).get("modified", 0)
            if base and was != base:
                raise Stale(doc["id"], _writers_since(doc["id"], base))
            kept = held if kept is None else kept
        doc.setdefault("meta", {})["modified"] = time.time()
        try:
            data = package.pack(doc, kept)
        except package.TooLarge:
            data = package.pack(*package.prune(doc, kept))
        _write(path, data)
        _note_writer(doc["id"], was, doc["meta"]["modified"], window)
    versions.after_save(doc, data)
    return model.summary(doc, len(data))


def _unreadable_row(path: Path, data: bytes, exc: Exception) -> dict | None:
    try:
        at = path.stat()
    except OSError:
        return None
    if not is_id(path.stem, "d_"):
        return None
    reason = str(exc) if isinstance(exc, model.InvalidDocument) else "the file is damaged or could not be read"
    return {"id": path.stem, "title": package.title_in(data) or path.name, "modified": at.st_mtime, "created": at.st_mtime, "words": 0, "bytes": at.st_size,
            "page": {"size": "letter", "width": 612.0, "height": 792.0, "orientation": "portrait"}, "unreadable": True, "reason": reason}


def listing(folder: Path | None = None) -> list[dict]:
    out = []
    for path in (folder or config.documents_dir()).glob(f"d_*{EXT}"):
        data = b""
        try:
            data = path.read_bytes()
            doc, _ = package.unpack(data)
            out.append(package.flag(model.summary(doc, len(data)), data))
        except Exception as exc:
            row = package.locked_row(exc) or _unreadable_row(path, data, exc)
            if row:
                out.append(row)
    return sorted(out, key=lambda s: s["modified"], reverse=True)


def trash(doc_id: str) -> None:
    path = _path(doc_id)
    if not path.is_file():
        raise NotFound(doc_id)
    with _lock:
        target = _path(doc_id, config.trash_dir())
        path.replace(target)
        os.utime(target)


def restore(doc_id: str) -> None:
    path = _path(doc_id, config.trash_dir())
    if not path.is_file():
        raise NotFound(doc_id)
    with _lock:
        if _path(doc_id).is_file():
            raise Conflict(doc_id)
        path.replace(_path(doc_id))


def trashed() -> list[dict]:
    rows = listing(config.trash_dir())
    for row in rows:
        try:
            row["deletedAt"] = _path(row["id"], config.trash_dir()).stat().st_mtime
        except OSError:
            row["deletedAt"] = 0
    return sorted(rows, key=lambda r: r["deletedAt"], reverse=True)


def purge(doc_id: str) -> None:
    path = _path(doc_id, config.trash_dir())
    if not path.is_file():
        raise NotFound(doc_id)
    with _lock:
        path.unlink()
    versions.forget(doc_id)


def empty_trash() -> int:
    gone = []
    with _lock:
        for path in config.trash_dir().glob(f"d_*{EXT}"):
            path.unlink(missing_ok=True)
            gone.append(path.stem)
    for doc_id in gone:
        if is_id(doc_id, "d_"):
            versions.forget(doc_id)
    return len(gone)


def add_media(doc_id: str, name: str, data: bytes) -> None:
    path = _path(doc_id)
    with _lock:
        if not path.is_file():
            raise NotFound(doc_id)
        doc, media = package.unpack(path.read_bytes())
        if name in media:
            return
        media[name] = data
        _write(path, package.pack(doc, media))


def media_file(doc_id: str, name: str) -> bytes:
    media = load(doc_id)[1]
    if name not in media:
        raise NotFound(name)
    return media[name]


def adopt(doc: dict, media: dict[str, bytes] | None = None, title: str = "") -> dict:
    fresh = copy.deepcopy(doc)
    fresh["id"] = new_id("d_")
    if title:
        fresh["title"] = title.strip()[:200]
    now = time.time()
    fresh.setdefault("meta", {}).update(created=now, modified=now)
    model.validate(fresh)
    fresh, media = package.prune(fresh, media)
    with _lock:
        _write(_path(fresh["id"]), package.pack(fresh, media))
    return fresh


def duplicate(doc_id: str) -> dict:
    doc, media = load(doc_id)
    return adopt(doc, media, f"{doc['title']} (copy)")

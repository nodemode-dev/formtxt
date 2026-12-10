import asyncio
import os
import secrets
import stat
import tempfile
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.routers import mcp, printing
from app.services import agents, exchange, package, store, tabular, versions_docs as docs
from app.services.exchange import common

router = APIRouter(prefix="/reports", tags=["reports"])


class Source(BaseModel):
    path: str = Field("", max_length=4096)
    sql: str = Field("", max_length=20000)
    records: list[dict] | None = Field(None, max_length=2000)


class Report(BaseModel):
    template: str = Field(..., min_length=1, max_length=80)
    data: Source
    mode: Literal["pages", "list"] = "list"
    groupBy: str = Field("", max_length=200)
    format: Literal["pdf", "docx", "ftxt"] = "pdf"
    out: str = Field("", max_length=4096)
    overwrite: bool = False
    title: str = Field("", max_length=200)


def _records(data: Source) -> list[dict]:
    if data.records is not None and data.path:
        raise HTTPException(422, "Give the data as a database query (path and sql) or as records, not both.")
    if data.records is not None:
        return [{str(k): "" if v is None else str(v) for k, v in r.items()} for r in data.records]
    if not data.path or not data.sql.strip():
        raise HTTPException(422, "Give the data as path and sql (one SELECT on a SQLite file) or as records.")
    try:
        rows = tabular.sqlite_rows(data.path, data.sql)["rows"]
    except tabular.Unreadable as exc:
        raise HTTPException(422, str(exc))
    head, body = rows[0], rows[1:]
    return [dict(zip(head, row)) for row in body]


AT_DIR = all(f in os.supports_dir_fd for f in (os.open, os.stat, os.replace, os.unlink)) and hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW")
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
NOFOLLOW_ANY = getattr(os, "O_NOFOLLOW_ANY", 0)


def _in_the_way(path: Path, info: os.stat_result) -> str | None:
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        return f"{path} is not a plain file, so the report was not written."
    if info.st_nlink > 1:
        return f"{path} has other names (hard links), so the report was not written."
    return None


def _plain(raw: str, field: str) -> Path:
    given = Path(raw)
    if raw != raw.strip() or ".." in given.parts or "\0" in raw:
        raise HTTPException(422, f"{field} must be a plain full path, with no spaces around it and no .. parts.")
    return given


def _target(out: str, fmt: str, overwrite: bool) -> Path | None:
    if not out:
        return None
    given = _plain(out, "out")
    if not given.is_absolute() or given.name in ("", ".", ".."):
        raise HTTPException(422, "out needs a full path to a file, such as /Users/me/invoice.pdf.")
    if given.suffix.lower() != f".{fmt}":
        raise HTTPException(422, f"out must end in .{fmt} to match format {fmt}.")
    folder = Path(os.path.realpath(given.parent))
    if not folder.is_dir():
        raise HTTPException(422, f"The folder {given.parent} does not exist.")
    path = folder / given.name
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return path
    except OSError as exc:
        raise HTTPException(422, f"{path} cannot be checked: {exc.strerror or exc}")
    why = _in_the_way(path, info)
    if why:
        raise HTTPException(409, why)
    if not overwrite:
        raise HTTPException(409, f"{path} already exists. Send overwrite true to replace it, or choose another name.")
    return path


def _source(data: Source) -> Source:
    if data.records is not None or not data.path:
        return data
    given = _plain(data.path, "data.path")
    if not given.is_absolute():
        raise HTTPException(422, "data.path needs a full path to a SQLite file.")
    real = Path(os.path.realpath(given))
    try:
        info = os.lstat(real)
    except OSError:
        raise HTTPException(422, f"No database file is at {given}.")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
        raise HTTPException(422, f"{given} is not a plain file with one name, so it was not read.")
    return data.model_copy(update={"path": str(real)})


def _folder_id(target: Path | None) -> tuple[int, int] | None:
    if target is None:
        return None
    info = os.stat(target.parent)
    return info.st_dev, info.st_ino


def _export(doc: dict, media: dict[str, bytes], fmt: str) -> bytes:
    if fmt == "pdf":
        return bytes(printing._pdf(doc, media, True, True).body)
    if fmt == "docx":
        try:
            return exchange.export(doc, media, "docx")[0]
        except common.Unsupported as exc:
            raise HTTPException(415, str(exc)) from exc
    return package.pack(*package.prune(doc, media))


def _write_at(folder: int, path: Path, data: bytes, overwrite: bool) -> None:
    name = path.name
    if not overwrite:
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644, dir_fd=folder)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        return
    tmp = f".formtxt-report-{secrets.token_hex(6)}"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o600, dir_fd=folder)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        try:
            info = os.stat(name, dir_fd=folder, follow_symlinks=False)
        except FileNotFoundError:
            info = None
        why = _in_the_way(path, info) if info is not None else None
        if why:
            raise HTTPException(409, why)
        if os.chmod in os.supports_dir_fd:
            os.chmod(tmp, (info.st_mode & 0o777) if info is not None else 0o644, dir_fd=folder)
        os.replace(tmp, name, src_dir_fd=folder, dst_dir_fd=folder)
    except BaseException:
        try:
            os.unlink(tmp, dir_fd=folder)
        except OSError:
            pass
        raise


def _write_by_path(path: Path, data: bytes, overwrite: bool) -> None:
    if not overwrite:
        with open(path, "xb") as fh:
            fh.write(data)
        return
    fd, tmp = tempfile.mkstemp(prefix=".formtxt-report-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        try:
            why = _in_the_way(path, os.lstat(path))
        except FileNotFoundError:
            why = None
        if why:
            raise HTTPException(409, why)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _write(path: Path, data: bytes, overwrite: bool, pinned: tuple[int, int] | None) -> None:
    try:
        if not AT_DIR:
            if pinned is None or _folder_id(path) != pinned:
                raise HTTPException(409, f"The folder {path.parent} changed while the report was being made, so it was not written.")
            _write_by_path(path, data, overwrite)
            return
        folder = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW | NOFOLLOW_ANY)
        try:
            opened = os.fstat(folder)
            if pinned is None or (opened.st_dev, opened.st_ino) != pinned:
                raise HTTPException(409, f"The folder {path.parent} changed while the report was being made, so it was not written.")
            _write_at(folder, path, data, overwrite)
        finally:
            os.close(folder)
    except FileExistsError:
        raise HTTPException(409, f"{path} already exists. Send overwrite true to replace it, or choose another name.")
    except OSError as exc:
        raise HTTPException(422, f"The report was not written to {path}: {exc.strerror or exc}")


def _run(body: Report, target: Path | None, pinned: tuple[int, int] | None) -> dict:
    try:
        template, _ = store.load(body.template)
    except store.NotFound:
        raise HTTPException(404, f"No document has the id {body.template}. List documents with GET /api/documents.")
    records = _records(body.data)
    title = body.title or f"{template.get('title', 'Report')} (report)"
    try:
        made = docs.merge(body.template, template, "", records, title, body.mode, body.groupBy)
    except (ValueError, store.NotFound) as exc:
        raise HTTPException(422, str(exc))
    written = ""
    if target is not None:
        doc, media = store.load(made["id"])
        _write(target, _export(doc, media, body.format), body.overwrite, pinned)
        written = str(target)
    used = min(len(records), 2000 if body.mode == "list" else 1000)
    return {"id": made["id"], "title": made["title"], "records": used, "file": written}


def _asked(body: Report, target: Path | None) -> dict:
    args = mcp.describe_args(body.model_dump())
    if target is None:
        return mcp.question("report", f"make a report from a template, without saving a file (tool report: {args})", file="")
    verb = "replace the file" if body.overwrite else "save it as"
    return mcp.question("report", f"make a report from a template and {verb} {target} (tool report: {args})", file=str(target))


@router.post("/run")
async def run(body: Report, request: Request) -> dict:
    if request.headers.get(agents.INAPP_HEADER) and not agents.is_inapp(request.headers.get(agents.INAPP_HEADER)):
        raise HTTPException(403, agents.CLOSED_REPLY)
    body = body.model_copy(update={"data": _source(body.data)})
    target = _target(body.out, body.format, body.overwrite)
    pinned = _folder_id(target)
    asked = _asked(body, target)
    by_window = request.scope.get("formtxt_caller") == "window"
    every_time = not by_window and (target is not None or bool(body.data.path))
    refusal = await mcp.attended(request, mcp.consent(agents.is_inapp(request.headers.get(agents.INAPP_HEADER)), asked, every_time, by_window))
    if refusal is mcp.HUNG_UP:
        raise HTTPException(499, "The caller went away before the person answered.")
    if refusal:
        raise HTTPException(403, refusal)
    return await asyncio.to_thread(_run, body, target, pinned)

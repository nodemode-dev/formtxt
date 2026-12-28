import asyncio
import json
import mimetypes
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core import agent_key, config, window_key
from app.core.local_guard import LocalGuard
from app.core.window_key import WindowKeyGuard
from app.routers import blocks, commands, data, documents, formula, live, mcp, stock, system, templates
from app.routers import ai, collab, exchange, formslot, objects, printing, proofing, refs, reports, review, versions
from app.routers import claude_code, terminal
from app.services import agents as _agents, claude_code as _claude_service, formslot as _formslot_service, terminal as _terminal_service
from app.services.model import InvalidDocument
from app.services.package import TooLarge

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("text/css", ".css")


def _write_discovery() -> None:
    info = {"port": config.port(), "pid": os.getpid(), "version": config.VERSION, "desktop": config.is_desktop(), "started": time.time()}
    try:
        config.discovery_path().write_text(json.dumps(info), encoding="utf-8")
    except OSError:
        pass


def _clear_discovery() -> None:
    try:
        info = json.loads(config.discovery_path().read_text(encoding="utf-8"))
        if info.get("pid") == os.getpid():
            config.discovery_path().unlink()
    except (OSError, ValueError):
        pass


@asynccontextmanager
async def lifespan(_: FastAPI):
    _write_discovery()
    agent_key.issue(config.data_dir())
    window_key.restore(config.data_dir())
    window_key.announce(config.env("WINDOW_URL") or f"http://127.0.0.1:{config.port()}")
    _terminal_service.bind(asyncio.get_running_loop())
    yield
    _claude_service.stop(quiet=True)
    _terminal_service.close_all()
    _formslot_service.stop()
    agent_key.withdraw()
    _clear_discovery()


app = FastAPI(title=config.APP_TITLE, version=config.VERSION, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.cors_origins(), allow_methods=["*"], allow_headers=["*"])
app.add_middleware(WindowKeyGuard, tab_token=lambda headers: _agents.is_inapp(headers.get(_agents.INAPP_HEADER)))
app.add_middleware(LocalGuard, origins=config.cors_origins())


@app.exception_handler(InvalidDocument)
def _invalid_document(_request, exc: InvalidDocument) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, 413 if isinstance(exc, TooLarge) else 422)


app.include_router(system.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(templates.router, prefix="/api")
app.include_router(data.router, prefix="/api")
app.include_router(formula.router, prefix="/api")
app.include_router(blocks.router, prefix="/api")
app.include_router(stock.router, prefix="/api")
for _area in (refs, review, versions, exchange, printing, proofing, ai, objects, collab, reports, formslot):
    app.include_router(_area.router, prefix="/api")
app.include_router(commands.router)
app.include_router(live.router)
app.include_router(mcp.router)
app.include_router(terminal.router)
app.include_router(claude_code.router)
app.include_router(claude_code.window_router)
app.include_router(claude_code.programs_router)

_dist = config.dist_dir()
if _dist is not None:
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="frontend")

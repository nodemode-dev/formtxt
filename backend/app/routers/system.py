import platform
import sys

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import PlainTextResponse

from app.core import config, window_key
from app.services import secrets, stock

router = APIRouter()


def _available(module: str) -> bool:
    try:
        __import__(module)
        return True
    except Exception:
        return False


@router.get("/health")
def health() -> dict:
    return {"ok": True, "app": config.APP_NAME, "version": config.VERSION}


@router.get("/version")
def version() -> dict:
    return {"app": config.APP_NAME, "title": config.APP_TITLE, "version": config.VERSION,
            "python": sys.version.split()[0], "platform": platform.system().lower()}


NOTICES_CAP = 16 * 1024 * 1024


@router.get("/notices", response_class=PlainTextResponse)
def notices() -> str:
    try:
        with open(config.notices_path(), "r", encoding="utf-8") as handle:
            text = handle.read(NOTICES_CAP + 1)
    except OSError:
        raise HTTPException(404, "The third-party notices are not in this build")
    if len(text) > NOTICES_CAP:
        raise HTTPException(500, "The third-party notices file is larger than expected")
    return text


@router.get("/capabilities")
def capabilities() -> dict:
    return {"docx": _available("docx"), "lxml": _available("lxml"), "desktop": config.is_desktop(),
            "dataDir": str(config.data_dir()), "port": config.port(), "platform": "android" if config.on_android() else "",
            "terminal": not config.on_android()}


@router.post("/window/key")
async def claim_window_key(request: Request) -> dict:
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    if not window_key.STATE["claimed"] and not window_key.claim_printable():
        raise HTTPException(404, window_key.CLAIM_CLOSED)
    try:
        body = await request.json()
    except ValueError:
        body = {}
    code = body.get("code") if isinstance(body, dict) else None
    key = window_key.claim(code)
    if key is None:
        if window_key.STATE["claimed"] and window_key.code_matches(code):
            raise HTTPException(409, "Another window already holds this engine's window key; use that window, or restart FormTxt")
        raise HTTPException(403, window_key.CLAIM_CLOSED)
    return {"key": key}


@router.post("/window/tickets")
def window_tickets(request: Request) -> dict:
    window_key.require(request)
    return {"param": window_key.TICKET_PARAM, "key": window_key.ticket_key(), "step": window_key.TICKET_STEP}


@router.get("/settings")
def get_settings() -> dict:
    s = config.read_settings()
    s.pop("pexelsKey", None)
    kept, last4 = stock.pexels_summary()
    return {**s, "pexelsKeySet": kept, "pexelsLast4": last4,"secretStore": secrets.where(), "secondWindowClaim": window_key.STATE["secondClaim"]}


@router.post("/settings")
def set_settings(patch: dict) -> dict:
    allowed = {k: v for k, v in patch.items() if k in {"author", "units", "defaultPageSize", "theme", "autosave", "pinned", "recentHidden", "keys", "pexelsKey", "stockImages", "linkPreviews", "autoVersionMinutes", "agentsAllowed", "agentsBlocked", "dockTourSeen"}}
    if "dockTourSeen" in allowed:
        allowed["dockTourSeen"] = allowed["dockTourSeen"] is True
    if "agentsBlocked" in allowed:
        allowed["agentsBlocked"] = allowed["agentsBlocked"] is True
    if "agentsAllowed" in allowed:
        allowed["agentsAllowed"] = allowed["agentsAllowed"] is True and allowed.get("agentsBlocked") is not True
    if allowed.get("agentsBlocked") is True:
        allowed["agentsAllowed"] = False
    elif allowed.get("agentsAllowed") is True:
        allowed["agentsBlocked"] = False
    if "autoVersionMinutes" in allowed:
        try:
            allowed["autoVersionMinutes"] = max(2.0, min(240.0, float(allowed["autoVersionMinutes"] or 10)))
        except (TypeError, ValueError):
            allowed.pop("autoVersionMinutes")
    if "linkPreviews" in allowed:
        allowed["linkPreviews"] = bool(allowed["linkPreviews"])
    if "pexelsKey" in allowed:
        cleaned = "".join(ch for ch in str(allowed.pop("pexelsKey") or "") if ch.isalnum())[:120]
        if cleaned:
            secrets.put("pexels", cleaned, stock.pexels_legacy_clear)
        else:
            secrets.delete("pexels", stock.pexels_legacy_clear)
    if "stockImages" in allowed:
        allowed["stockImages"] = bool(allowed["stockImages"])
    if "keys" in allowed:
        raw = allowed["keys"] if isinstance(allowed["keys"], dict) else {}
        allowed["keys"] = {str(cid)[:120]: [str(k)[:40] for k in combos][:4] for cid, combos in list(raw.items())[:2000] if isinstance(combos, list)}
    if "author" in allowed:
        allowed["author"] = str(allowed["author"] or "")[:200]
    for key in ("pinned", "recentHidden"):
        if key in allowed:
            allowed[key] = [str(i)[:80] for i in allowed[key] if isinstance(i, str)][:500] if isinstance(allowed[key], list) else []
    merged = config.write_settings(allowed)
    merged.pop("pexelsKey", None)
    kept, last4 = stock.pexels_summary()
    return {**merged, "pexelsKeySet": kept, "pexelsLast4": last4,"secretStore": secrets.where()}

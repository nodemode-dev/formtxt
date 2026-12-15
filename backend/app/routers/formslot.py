from fastapi import APIRouter, Body, HTTPException
from starlette.concurrency import run_in_threadpool

from app.services import formslot

router = APIRouter(prefix="/formslot", tags=["formslot"])


@router.get("")
async def status() -> dict:
    return await run_in_threadpool(formslot.status)


@router.post("/call")
async def call(body: dict = Body(...)) -> dict:
    args = body.get("arguments") if isinstance(body.get("arguments"), dict) else {}
    try:
        return await run_in_threadpool(formslot.call, str(body.get("name") or "")[:120], args)
    except (formslot.FormSlotError, OSError) as exc:
        raise HTTPException(502, str(exc)) from None

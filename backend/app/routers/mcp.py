import asyncio
import contextvars
import hashlib
import json
import re
import secrets
import time
import unicodedata
from typing import Any

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from app.core import config
from app.routers import commands
from app.services import agents, bridge, person_only

router = APIRouter()

SUPPORTED = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
WINDOW_ONLY = person_only.PERSON_ONLY
CONSENT_SECONDS = 90
DECLINE_SECONDS = 120
MAX_BODY = 8 * 1024 * 1024
MAX_WAITING = 4
ASK_ARGS_MAX = 20_000
NAME_MAX = 60
ANSWERS = ("deny", "once", "always")
ALWAYS = "tool"
NO_ALWAYS = frozenset({"run_command", "report"})
SECRET_WORDS = frozenset({"token", "secret", "password", "passwd", "credential", "auth", "bearer", "cookie", "apikey"})
SECRET_PAIRS = frozenset({"api", "access", "secret", "private", "signing"})
NAME_WORDS = re.compile(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])")
OPENER_PREFIX = re.compile(r"^(file|data|pipe|concat|subfile)[:,]", re.IGNORECASE)
HIDDEN_CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp", "Co", "Cs", "Cn"})
DRIVE = re.compile(r"[A-Za-z]:([\\/]|$)")
BUSY = "FormTxt already has questions waiting for the person. Wait for them to be answered, then retry."
TOO_LONG = ("The arguments of this call are too long to show the person in full, so it was not asked. Split the work into "
            "smaller calls, then retry.")
NO_WINDOW = "No FormTxt window is open. Start it with ./formtxt and open the app, then retry."
PATH_REFUSED = ("FormTxt's commands take no file or folder paths from agents, so a value that looks like one (a full path, ~, "
                "a .. part, a drive letter or a file: address) is refused. Leave it out, or ask the person to do this step "
                "in the window.")
PARAMS_REFUSED = "{cid} does not take {keys} from an agent. It takes: {takes}. describe_command shows what a command reads."
HINTS = ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")
SESSION_HEADER = "Mcp-Session-Id"
SESSIONS_KEPT = 200
HUNG_UP = object()
_state: dict = {"client": "", "at": 0.0}
_declined: dict[str, float] = {}
ALWAYS_TOOLS: set[str] = set()
_waiting = {"count": 0}
_sessions: dict[str, str] = {}
_caller: contextvars.ContextVar[str] = contextvars.ContextVar("formtxt_mcp_caller", default="")


def _tool(name: str, title: str, description: str, props: dict, required: list[str] | None = None, *,
          readOnlyHint: bool, destructiveHint: bool, idempotentHint: bool, openWorldHint: bool) -> dict:
    hints = {"readOnlyHint": readOnlyHint, "destructiveHint": destructiveHint, "idempotentHint": idempotentHint, "openWorldHint": openWorldHint}
    if any(not isinstance(v, bool) for v in hints.values()):
        raise TypeError(f"{name}: every hint must be True or False")
    if readOnlyHint and destructiveHint:
        raise ValueError(f"{name}: a read-only tool cannot be destructive")
    if not title or title == name:
        raise ValueError(f"{name}: needs a human title")
    if any(key not in props for key in required or []):
        raise ValueError(f"{name}: a required argument is not in its properties")
    schema = {"type": "object", "properties": props, "additionalProperties": False}
    if required:
        schema["required"] = list(required)
    return {"name": name, "title": title, "description": description, "inputSchema": schema, "annotations": {"title": title, **hints}}


ID_PROP = {"type": "string", "minLength": 1, "maxLength": 200, "description": "A command id from list_commands, such as format.bold"}
TOOLS = [
    _tool("list_commands", "List the window's commands",
          "List the commands the FormTxt window can run: id, label, group, description, keys and parameters. Filter with text (words that must all appear) or group. The list comes from the open window; when it is empty, ask the person to open FormTxt (./formtxt).",
          {"text": {"type": "string", "maxLength": 200}, "group": {"type": "string", "maxLength": 200}},
          readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
    _tool("describe_command", "Describe one command", "Describe one command and its parameters.", {"id": ID_PROP}, ["id"],
          readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
    _tool("run_command", "Run a command in the window",
          "Run one command by id with params in the open FormTxt window, on the document the person has open; they see it happen and Undo reverses most changes. The person is asked in the window before each run, with every argument shown. Commands can change and save the document, run macros and add-ins, and fetch web content. Params must be ones the command declares, and params that name files or folders are refused. The terminal, Claude Code and chat commands, the cloud storage setting and setting or removing a document password are the person's own and are refused.",
          {"id": ID_PROP, "params": {"type": "object"}}, ["id"],
          readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=True),
]
_BY_NAME = {t["name"]: t for t in TOOLS}
_JSON_TYPES = {"string": (str,), "object": (dict,), "array": (list,), "boolean": (bool,), "number": (int, float), "integer": (int,)}


def text_result(value: Any, error: bool = False) -> dict:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    out = {"content": [{"type": "text", "text": text}], "isError": error}
    if not isinstance(value, str) and not error:
        out["structuredContent"] = value if isinstance(value, dict) else {"result": value}
    return out


def _type_ok(value: Any, kind: str) -> bool:
    if isinstance(value, bool) and kind in ("integer", "number"):
        return False
    return isinstance(value, _JSON_TYPES.get(kind, (object,)))


def _bad_args(name: str, args: Any) -> str | None:
    tool = _BY_NAME[name]
    props, required = tool["inputSchema"]["properties"], tool["inputSchema"].get("required", [])
    takes = ", ".join(f"{k} ({v['type']}{', required' if k in required else ''})" for k, v in props.items())
    if not isinstance(args, dict):
        return f"{name} takes an object of arguments: {takes}."
    unknown = sorted(str(k) for k in args if k not in props)
    if unknown:
        return f"{name} does not take {', '.join(unknown)}. It takes: {takes}."
    missing = [k for k in required if k not in args]
    if missing:
        return f"{name} needs {', '.join(missing)}. It takes: {takes}."
    for key, value in args.items():
        rule = props[key]
        if not _type_ok(value, rule["type"]):
            return f"{name}: {key} must be a {rule['type']}. It takes: {takes}."
        if isinstance(value, str) and (len(value) < rule.get("minLength", 0) or len(value) > rule.get("maxLength", len(value))):
            return f"{name}: {key} must be {rule.get('minLength', 0)} to {rule.get('maxLength')} characters. It takes: {takes}."
    return None


def _looks_like_path(text: str) -> bool:
    raw = text.strip()
    if not raw:
        return False
    if raw[0] in "/\\~" or DRIVE.match(raw) or OPENER_PREFIX.match(raw):
        return True
    return ".." in re.split(r"[\\/]", raw)


def _path_values(value: Any) -> bool:
    if isinstance(value, str):
        return _looks_like_path(value)
    if isinstance(value, dict):
        return any(_looks_like_path(str(k)) or _path_values(v) for k, v in value.items())
    if isinstance(value, list):
        return any(_path_values(v) for v in value)
    return False


def _param_refusal(cid: str, params: dict) -> str | None:
    takes = commands.agent_params(cid)
    unknown = sorted(str(k) for k in params if k not in takes)
    if unknown:
        return PARAMS_REFUSED.format(cid=cid, keys=", ".join(unknown), takes=", ".join(takes) or "no params")
    if _path_values(params):
        return PATH_REFUSED
    return None


def _shown(text: str) -> str:
    return "".join(f"\\u{{{ord(ch):04X}}}" if unicodedata.category(ch) in HIDDEN_CATEGORIES else ch for ch in text)


def _ask_name(raw: Any) -> str:
    name = unicodedata.normalize("NFKC", str(raw or "")).strip() or "unnamed"
    shown = _shown(name)
    return f"Outside agent: {shown[:NAME_MAX]}{'...' if len(shown) > NAME_MAX else ''}"


def is_secret_name(name: Any) -> bool:
    words = [w.lower() for part in re.split(r"[_\-\s]+", str(name)) for w in NAME_WORDS.findall(part)]
    if any(w in SECRET_WORDS for w in words):
        return True
    return any(a in SECRET_PAIRS and b == "key" for a, b in zip(words, words[1:]))


def _fingerprint(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return f"(hidden, sha256 {hashlib.sha256(raw).hexdigest()[:8]})"


def _masked(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _fingerprint(v) if is_secret_name(k) else v for k, v in value.items()}
    return value


def describe_args(args: dict) -> str:
    return _shown(json.dumps(_masked(args), ensure_ascii=False, sort_keys=True))


def window_only(cid: str) -> bool:
    return person_only.person_only(cid)


def remember(client: str) -> str:
    sid = secrets.token_urlsafe(18)
    _sessions[sid] = "" if client == agents.INAPP_CLIENT else client
    for old in list(_sessions)[:-SESSIONS_KEPT]:
        _sessions.pop(old, None)
    return sid


def question(tool: str, what: str, **more: Any) -> dict:
    return {"agent": _caller.get() or _ask_name(None), "tool": tool, "what": _shown(what), **more}


async def attended(request: Request, work: Any) -> Any:
    task = asyncio.ensure_future(work)
    while True:
        done, _ = await asyncio.wait({task}, timeout=1.0)
        if done:
            return task.result()
        if await request.is_disconnected():
            task.cancel()
            await asyncio.wait({task})
            return HUNG_UP


async def consent(inapp: bool, ask: dict | None = None, every_time: bool = False, window: bool = False) -> str | None:
    if agents.blocked():
        return agents.BLOCKED_REPLY
    tool = str((ask or {}).get("tool") or "run_command")
    switch_covers = agents.allowed() and (window or tool not in NO_ALWAYS)
    if inapp or (not every_time and (switch_covers or tool in ALWAYS_TOOLS)):
        return None
    if time.monotonic() < _declined.get(tool, 0.0):
        hint = "" if tool in NO_ALWAYS else " or to turn on Allow outside agents in Preferences"
        return f"The person chose not to allow this {tool} just now. Ask them to allow it in the FormTxt window{hint}, then retry."
    if not bridge.connected():
        return NO_WINDOW
    answers = [a for a in ANSWERS if a != "always" or (tool not in NO_ALWAYS and not every_time)]
    asked = {"agent": _ask_name(None), "tool": tool, "what": "", **(ask or {}), "answers": answers, "always": ALWAYS, "seconds": CONSENT_SECONDS, "expiresAt": round(time.time() + CONSENT_SECONDS, 3)}
    if len(str(asked["what"])) + len(str(asked["agent"])) > ASK_ARGS_MAX:
        return TOO_LONG
    if _waiting["count"] >= MAX_WAITING:
        return BUSY
    _waiting["count"] += 1
    try:
        answer = await bridge.call("__consent__", asked, CONSENT_SECONDS, withdraw=True)
    finally:
        _waiting["count"] -= 1
    result = answer.get("result") if answer.get("ok") and isinstance(answer.get("result"), dict) else {}
    if result.get("allowed") is True:
        if result.get("once") is not True and "always" in answers:
            ALWAYS_TOOLS.add(tool)
        return None
    if answer.get("ok"):
        _declined[tool] = time.monotonic() + DECLINE_SECONDS
        return f"The person did not allow this {tool} in FormTxt. Do not retry unless they ask you to."
    return "Nobody answered the question in the FormTxt window in time. Ask the person, then retry."


async def call_tool(name: str, args: dict, inapp: bool) -> dict:
    bad = _bad_args(name, args)
    if bad:
        return text_result(bad, True)
    if agents.blocked():
        return text_result(agents.BLOCKED_REPLY, True)
    if name == "list_commands":
        rows = commands.search(str(args.get("group") or ""), str(args.get("text") or ""))
        listing = [{**c, "windowOnly": True} if window_only(str(c.get("id", ""))) else c for c in rows]
        hint = "" if commands._state["commands"] else "The catalogue is empty: ask the person to open the FormTxt window (./formtxt), wait a few seconds, then list again."
        return text_result({"shown": len(listing), "commands": listing, **({"hint": hint} if hint else {})})
    cid = str(args.get("id") or "").strip()
    if not cid:
        return text_result("Give the command id; list_commands names them.", True)
    if name == "describe_command":
        found = commands.find(cid)
        if found is None:
            return text_result(f"No command has the id {cid}. Call list_commands with a word to find it.", True)
        return text_result({**found, **({"windowOnly": True} if window_only(cid) else {})})
    if window_only(cid):
        return text_result(f"{cid} is only available in the FormTxt window, so a person runs it. Do not retry.", True)
    params = args.get("params") if isinstance(args.get("params"), dict) else {}
    refused = _param_refusal(cid, params)
    if refused:
        return text_result(refused, True)
    label = str((commands.find(cid) or {}).get("label") or cid).strip()
    what = f"run the command {label} (tool run_command: id={cid}, params={describe_args(params)})"
    refusal = await consent(inapp, question("run_command", what, command=cid))
    if refusal:
        return text_result(refusal, True)
    out = await commands.execute(cid, params)
    if out.get("ok"):
        result = out.get("result")
        return text_result(result if isinstance(result, dict) else {"ok": True, "result": result})
    return text_result(str(out.get("error") or "The command failed."), True)


def rpc_error(request_id: Any, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


async def dispatch(message: Any, inapp: bool) -> dict | None:
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return rpc_error(None, -32600, "invalid request")
    method = message.get("method")
    request_id = message.get("id")
    params = message.get("params") or {}
    if not isinstance(method, str):
        return rpc_error(request_id, -32600, "invalid request")
    if "id" not in message:
        return None
    if not isinstance(params, dict):
        return rpc_error(request_id, -32602, "params must be an object")
    if method == "initialize":
        asked = params.get("protocolVersion")
        info = params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else {}
        _state.update(client=agents.INAPP_CLIENT if inapp else _ask_name(info.get("name")), at=time.time())
        result = {
            "protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": config.APP_NAME, "title": config.APP_TITLE, "version": config.VERSION},
            "instructions": "FormTxt edits the document open in its window. Find commands with list_commands, read one with describe_command, then run_command. Each run is one Undo step the person sees.",
        }
        return {"jsonrpc": "2.0", "id": request_id, "result": result}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments")
        if name not in _BY_NAME:
            return rpc_error(request_id, -32602, f"unknown tool {name}")
        try:
            outcome = await call_tool(str(name), {} if arguments is None else arguments, inapp)
        except Exception as exc:
            outcome = text_result(f"the tool failed: {exc}", True)
        return {"jsonrpc": "2.0", "id": request_id, "result": outcome}
    return rpc_error(request_id, -32601, f"method not found: {method}")


@router.get("/mcp")
def describe_endpoint(request: Request) -> Response:
    if "text/event-stream" in request.headers.get("accept", ""):
        return Response(status_code=405, headers={"Allow": "POST, DELETE"})
    return JSONResponse({"name": config.APP_NAME, "version": config.VERSION, "transport": "http", "protocolVersions": list(SUPPORTED), "tools": [t["name"] for t in TOOLS]})


@router.delete("/mcp")
def end_session(request: Request) -> Response:
    _sessions.pop(request.headers.get(SESSION_HEADER) or "", None)
    return Response(status_code=204)


@router.post("/mcp")
async def rpc(request: Request) -> Response:
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        return JSONResponse(rpc_error(None, -32600, "send the request as application/json"), status_code=415)
    raw = await request.body()
    if len(raw) > MAX_BODY:
        return JSONResponse(rpc_error(None, -32600, "the request is too large"), status_code=413)
    try:
        body = json.loads(raw or b"null")
    except ValueError:
        return JSONResponse(rpc_error(None, -32700, "parse error"), status_code=400)
    inapp = agents.is_inapp(request.headers.get(agents.INAPP_HEADER))
    if request.headers.get(agents.INAPP_HEADER) and not inapp:
        return JSONResponse(rpc_error(body.get("id") if isinstance(body, dict) else None, -32001, agents.CLOSED_REPLY), status_code=403)
    _caller.set("" if inapp else _sessions.get(request.headers.get(SESSION_HEADER) or "", ""))
    if isinstance(body, list):
        replies = [reply for reply in [await dispatch(item, inapp) for item in body] if reply is not None]
        return JSONResponse(replies) if replies else Response(status_code=202)
    reply = await attended(request, dispatch(body, inapp))
    if reply is None or reply is HUNG_UP:
        return Response(status_code=202)
    opened = isinstance(body, dict) and body.get("method") == "initialize" and "result" in reply
    return JSONResponse(reply, headers={SESSION_HEADER: remember(_state["client"])} if opened else None)


@router.get("/api/mcp/status")
def status(request: Request) -> dict:
    server = request.scope.get("server")
    port = server[1] if server and server[1] else config.port()
    return {"live": bridge.connected(), "allowed": agents.allowed(), "endpoint": f"http://127.0.0.1:{port}/mcp",
            "tools": len(TOOLS), "lastClient": _state["client"], "lastClientAt": _state["at"]}

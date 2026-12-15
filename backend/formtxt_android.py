import importlib
import logging
import os
import socket
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
_HELD: dict = {}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _environment(home: str, native: str, port: int) -> Path:
    data = Path(home) / "FormTxt"
    resources = Path(importlib.import_module("formtxt_res").__file__).resolve().parent
    os.environ["HOME"] = home
    os.environ["FORMTXT_DATA_DIR"] = str(data)
    os.environ["FORMTXT_PORT"] = str(port)
    os.environ["FORMTXT_ENGINE_PORT"] = str(port)
    os.environ["FORMTXT_PLATFORM"] = "android"
    os.environ["FORMTXT_DESKTOP"] = "1"
    os.environ["FORMTXT_WINDOW_KEY_STDOUT"] = "1"
    os.environ["FORMTXT_DIST"] = str(resources / "frontend_dist")
    os.environ["FORMTXT_FONTS_DIR"] = str(resources / "fonts")
    os.environ["FORMTXT_WORDNET_DIR"] = str(resources / "wordnet")
    os.environ["FORMTXT_NOTICES"] = str(resources / "THIRD-PARTY-NOTICES.txt")
    os.environ.setdefault("TMPDIR", str(Path(home) / "tmp"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    formslot = Path(native) / "libformslot.so" if native else None
    if formslot and formslot.is_file():
        os.environ["FORMTXT_FORMSLOT_BIN"] = str(formslot)
    data.mkdir(parents=True, exist_ok=True)
    return data


def start(home: str, native: str = "", secret: bytes = b"") -> str:
    if _HELD.get("address"):
        return _HELD["address"]
    port = _free_port()
    data = _environment(home, native, port)

    import uvicorn

    from app.core import config, runtime
    from app.services import secrets

    if secret:
        secrets.use_key(bytes(secret))

    try:
        runtime.start_logging(config.data_dir())
    except OSError:
        pass
    log = logging.getLogger("formtxt")
    from app.core import window_key
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
                                           lifespan="on", log_level="info", access_log=False))
    failure: list[BaseException] = []

    def serve() -> None:
        try:
            server.run()
        except BaseException as err:
            failure.append(err)
            log.exception("the engine stopped on an error")

    thread = threading.Thread(target=serve, name="formtxt-engine", daemon=True)
    thread.start()
    deadline = time.monotonic() + START_LIMIT
    while not server.started:
        if failure or not thread.is_alive():
            raise RuntimeError(f"the engine stopped before it served: {failure[0] if failure else 'no reason given'}")
        if time.monotonic() > deadline:
            raise RuntimeError(f"the engine did not start within {int(START_LIMIT)} seconds")
        time.sleep(0.05)
    log.info("android engine serving on 127.0.0.1:%s with data in %s", port, data)
    _HELD.update(server=server, thread=thread, address=f"http://127.0.0.1:{port}\n{window_key.KEY}")
    return _HELD["address"]


def stop() -> None:
    server = _HELD.get("server")
    if server is not None:
        server.should_exit = True


def wait() -> None:
    thread = _HELD.get("thread")
    if thread is not None:
        thread.join()
    _HELD.pop("address", None)

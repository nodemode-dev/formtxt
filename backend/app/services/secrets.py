import base64
import json
import os
import tempfile
import threading
from pathlib import Path

from app.core import config

SERVICE = "formtxt"


def _store():
    try:
        import keyring
        from keyring.backends import fail, null
        kr = keyring.get_keyring()
    except Exception:
        return None
    if isinstance(kr, (fail.Keyring, null.Keyring)) or getattr(kr, "priority", 1) <= 0:
        return None
    return kr


def where() -> dict:
    kr = _store()
    return {"store": "system" if kr else "file", "backend": type(kr).__name__ if kr else "encrypted file readable only by you" + (", its key in the Android Keystore" if _given["key"] else "")}


SEALED = "ftxs1:"
STORE_KEY = ".store-key"
_given: dict = {"key": None}


def use_key(raw: bytes) -> None:
    if len(raw) != 32:
        raise ValueError("the secrets key must be 32 bytes")
    _given["key"] = raw


def _file(name: str) -> Path:
    return config.data_dir() / "secrets" / f"{name}.key"


def _folder() -> Path:
    folder = config.data_dir() / "secrets"
    folder.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(folder, 0o700)
    except OSError:
        pass
    return folder


def _store_key() -> bytes:
    if _given["key"]:
        return _given["key"]
    path = _folder() / STORE_KEY
    try:
        found = path.read_bytes()
        if len(found) == 32:
            return found
    except OSError:
        pass
    made = os.urandom(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(made)
    return made


def _seal(value: str) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = os.urandom(12)
    return SEALED + base64.b64encode(nonce + AESGCM(_store_key()).encrypt(nonce, value.encode("utf-8"), b"formtxt-secret")).decode("ascii")


def _open(text: str) -> str | None:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    try:
        raw = base64.b64decode(text[len(SEALED):])
        return AESGCM(_store_key()).decrypt(raw[:12], raw[12:], b"formtxt-secret").decode("utf-8")
    except (ValueError, InvalidTag):
        return None


def _file_read(name: str) -> str | None:
    try:
        text = _file(name).read_text(encoding="utf-8")
    except OSError:
        return None
    if not text:
        return None
    if text.startswith(SEALED):
        return _open(text)
    _file_write(name, text)
    return text


def _file_write(name: str, value: str) -> None:
    path = _folder() / f"{name}.key"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(_seal(value))
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _file_clear(name: str) -> None:
    try:
        _file(name).unlink()
    except OSError:
        pass


INDEX = "keys.json"
_held: dict[str, str] = {}
_lock = threading.RLock()


def _listed() -> dict:
    try:
        found = json.loads((config.data_dir() / INDEX).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _note(name: str, value: str | None) -> None:
    if value:
        _held[name] = value
    else:
        _held.pop(name, None)
    entry = {"last4": value[-4:] if len(value) >= 8 else ""} if value else None
    found = _listed()
    if name in found and found[name] == entry:
        return
    fd, temp = tempfile.mkstemp(dir=config.data_dir(), prefix=".keys-", suffix=".tmp")
    try:
        os.chmod(temp, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({**found, name: entry}, f)
        os.replace(temp, config.data_dir() / INDEX)
    except OSError:
        os.unlink(temp)


def summary(name: str, legacy_read=None, legacy_clear=None) -> tuple[bool, str]:
    found = _listed()
    if name not in found:
        value = get(name, legacy_read, legacy_clear)
        return bool(value), value[-4:] if value and len(value) >= 8 else ""
    entry = found[name]
    return isinstance(entry, dict), str(entry.get("last4", "")) if isinstance(entry, dict) else ""


def get(name: str, legacy_read=None, legacy_clear=None) -> str | None:
    with _lock:
        if name in _held:
            return _held[name]
        value, refused = _fetch(name, legacy_read, legacy_clear)
        if value or not refused:
            _note(name, value)
        return value


def _fetch(name: str, legacy_read, legacy_clear) -> tuple[str | None, bool]:
    kr = _store()
    if not kr:
        value = _file_read(name)
        if value:
            return value, False
        old = legacy_read() if legacy_read else None
        if old:
            _file_write(name, old)
            if legacy_clear:
                legacy_clear()
        return old, False
    refused = False
    try:
        value = kr.get_password(SERVICE, name)
    except Exception:
        value, refused = None, True
    if value:
        return value, False
    old = _file_read(name) or (legacy_read() if legacy_read else None)
    if old:
        try:
            kr.set_password(SERVICE, name, old)
            if kr.get_password(SERVICE, name) == old:
                _file_clear(name)
                if legacy_clear:
                    legacy_clear()
        except Exception:
            pass
    return old, refused


def put(name: str, value: str, legacy_clear=None) -> str:
    with _lock:
        place = _put(name, value, legacy_clear)
        _note(name, value)
        return place


def _put(name: str, value: str, legacy_clear) -> str:
    kr = _store()
    if kr:
        try:
            kr.set_password(SERVICE, name, value)
            if kr.get_password(SERVICE, name) == value:
                _file_clear(name)
                if legacy_clear:
                    legacy_clear()
                return "system"
        except Exception:
            pass
    _file_write(name, value)
    if legacy_clear:
        legacy_clear()
    return "file"


def delete(name: str, legacy_clear=None) -> None:
    with _lock:
        _delete(name, legacy_clear)
        _note(name, None)


def _delete(name: str, legacy_clear) -> None:
    kr = _store()
    if kr:
        try:
            kr.delete_password(SERVICE, name)
        except Exception:
            pass
    _file_clear(name)
    if legacy_clear:
        legacy_clear()

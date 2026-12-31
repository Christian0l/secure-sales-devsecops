"""
Bitácora en archivo (JSON Lines) encadenada por hash.
Cada registro apunta al anterior, como los nodos de una lista enlazada:
si alguien edita o borra una línea del medio, la cadena se rompe.
"""
import hashlib
import json
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from filelock import FileLock

GENESIS = "0" * 64


def _digest(entry):
    text = json.dumps(entry, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _path():
    return Path(settings.AUDIT_LOG_FILE)


def _read():
    try:
        with _path().open(encoding="utf-8") as file:
            return [json.loads(line) for line in file if line.strip()]
    except FileNotFoundError:
        return []


def record(user, action, detail=""):
    _path().parent.mkdir(parents=True, exist_ok=True)
    # Candado: dos procesos no pueden encadenar sobre el mismo registro
    with FileLock(f"{_path()}.lock"):
        entries = _read()
        entry = {
            "date": timezone.localtime().isoformat(timespec="seconds"),
            "user": str(user),
            "action": action,
            "detail": detail,
            "previous": entries[-1]["hash"] if entries else GENESIS,
        }
        entry["hash"] = _digest(entry)
        with _path().open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def verify():
    """Devuelve (True, cantidad) o (False, número de la primera línea rota)."""
    previous = GENESIS
    entries = _read()
    for number, entry in enumerate(entries, start=1):
        stored = entry.pop("hash", None)
        if entry.get("previous") != previous or _digest(entry) != stored:
            return False, number
        previous = stored
    return True, len(entries)

import json
import os
import shutil
import threading
from pathlib import Path
from typing import Any

from config import BACKUP_DIR

_locks: dict[str, threading.RLock] = {}

def _lock_for(path: Path) -> threading.RLock:
    key = str(path.resolve())
    if key not in _locks:
        _locks[key] = threading.RLock()
    return _locks[key]

def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        write_json(path, default)
        return default
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Corrupt or unreadable data file: {path.name}") from exc

def write_json(path: Path, data: Any, backup: bool = False) -> None:
    lock = _lock_for(path)
    with lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        if backup and path.exists():
            shutil.copy2(path, BACKUP_DIR / f"{path.stem}-backup.json")
        temp = path.with_suffix(path.suffix + ".tmp")
        with temp.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)

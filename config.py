from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
BACKUP_DIR = DATA_DIR / "backups"

def _load_ai_settings() -> dict[str, str]:
    candidates = (
        BASE_DIR / ".env",
        BASE_DIR.parent / ".env",
        BASE_DIR.parents[1] / "RythuMitra" / ".env",
    )
    settings: dict[str, str] = {}
    allowed = {"GEMINI_API_KEY", "GROQ_API_KEY", "GEMINI_MODEL", "GROQ_MODEL"}
    for path in candidates:
        if not path.is_file():
            continue
        try:
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                name, value = stripped.split("=", 1)
                name = name.strip()
                if name not in allowed or name in settings:
                    continue
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]
                if value:
                    settings[name] = value
        except OSError:
            continue
    return settings

for directory in (DATA_DIR, LOG_DIR, BACKUP_DIR):
    directory.mkdir(parents=True, exist_ok=True)

_ai_settings = _load_ai_settings()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or _ai_settings.get("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY") or _ai_settings.get("GROQ_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or _ai_settings.get("GEMINI_MODEL", "gemini-1.5-flash")
GROQ_MODEL = os.getenv("GROQ_MODEL") or _ai_settings.get("GROQ_MODEL", "openai/gpt-oss-20b")

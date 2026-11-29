import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Simple pure-python .env loader (zero external dependencies)
env_file = BASE_DIR / ".env"
if env_file.exists():
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    except Exception:
        pass

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "huihui_ai/qwen2.5-coder-abliterate:14b")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

# Safety Guards
CONFIRM_SHELL = os.getenv("CONFIRM_SHELL", "true").strip().lower() in ("1", "true", "yes", "on")
ALLOW_FILE_DELETE = os.getenv("ALLOW_FILE_DELETE", "false").strip().lower() in ("1", "true", "yes", "on")

WORKSPACE_DIR = BASE_DIR / "workspace"
WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

"""Panda configuration — everything environment-specific comes from
environment variables, so the same code runs locally, in Docker, and in
Kubernetes without changes. See .env.example for the shape."""
import os
from pathlib import Path

# services/panda/ locally, /app in Docker — the session file lives
# next to the service so learners can open it and watch it change.
_SERVICE_DIR = Path(__file__).resolve().parent.parent


class Config:
    APP_ENV = os.environ.get("APP_ENV", "local")
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))

    # Sessions (APIs #7/#8): plain-text session store + lifetime.
    SESSION_FILE = os.environ.get("PANDA_SESSION_FILE", str(_SERVICE_DIR / "cookie_sessions.txt"))
    SESSION_LIFETIME_SECONDS = int(os.environ.get("PANDA_SESSION_LIFETIME_SECONDS", "600"))

"""Application configuration loaded from environment variables and source paths."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _resolve_rules_path(raw_path: str | None) -> Path:
    """Resolve rules.json path relative to project root rather than CWD."""
    if not raw_path:
        return PROJECT_ROOT / "data" / "processed" / "rules.json"
    candidate = Path(raw_path)
    return candidate if candidate.is_absolute() else (PROJECT_ROOT / candidate).resolve()


def _parse_cors_origins(raw_origins: str | None) -> list[str]:
    """Parse comma-separated CORS origins with localhost:5173 as default."""
    if not raw_origins:
        return ["http://localhost:5173"]
    origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    return origins or ["http://localhost:5173"]


class Config:
    """Default Flask configuration for the Career Guidance backend."""

    SERVICE_NAME: str = "career-guidance-backend"
    HOST: str = os.getenv("FLASK_HOST", "127.0.0.1")
    PORT: int = int(os.getenv("FLASK_PORT", "5000"))
    DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    CORS_ORIGINS: list[str] = _parse_cors_origins(os.getenv("CORS_ORIGINS"))
    RULES_PATH: Path = _resolve_rules_path(os.getenv("RULES_PATH"))

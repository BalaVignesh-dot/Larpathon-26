"""Environment-based configuration.

All secrets come from environment variables (loaded from `.env` in
development). Nothing sensitive is hardcoded here.
"""
from __future__ import annotations

import os
import secrets
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


class BaseConfig:
    APP_NAME = "AthletiQ"
    ENV_NAME = "base"

    SECRET_KEY = os.environ.get("SECRET_KEY") or None

    # MongoDB
    MONGO_URI = os.environ.get("MONGO_URI") or None
    MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME", "athletiq")
    MONGO_SERVER_SELECTION_TIMEOUT_MS = _env_int("MONGO_SERVER_SELECTION_TIMEOUT_MS", 8000)
    AUTO_INIT_DB = _env_bool("AUTO_INIT_DB", True)
    ENABLE_SCHEMA_VALIDATION = True

    # Sessions & cookies
    SESSION_COOKIE_NAME = "athletiq_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    REMEMBER_COOKIE_NAME = "athletiq_remember"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = False
    REMEMBER_COOKIE_DURATION = timedelta(days=14)

    # CSRF
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Uploads (enforced by Werkzeug before the request reaches a view)
    MAX_CONTENT_LENGTH = _env_int("MAX_UPLOAD_MB", 200) * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "instance" / "uploads"
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "webm", "mkv"}

    # Rate limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_HEADERS_ENABLED = True
    LOGIN_RATE_LIMIT = os.environ.get("LOGIN_RATE_LIMIT", "10 per minute;50 per hour")
    REGISTER_RATE_LIMIT = os.environ.get("REGISTER_RATE_LIMIT", "5 per minute;30 per hour")

    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
    LOG_JSON = _env_bool("LOG_JSON", False)

    TRUST_PROXY = _env_bool("TRUST_PROXY", False)
    PREFERRED_URL_SCHEME = "http"

    @classmethod
    def validate(cls, app_config: dict) -> None:
        """Hook for environment-specific checks. Raises RuntimeError on misconfiguration."""


class DevelopmentConfig(BaseConfig):
    ENV_NAME = "development"
    DEBUG = True

    @classmethod
    def validate(cls, app_config: dict) -> None:
        if not app_config.get("SECRET_KEY"):
            # Ephemeral key: sessions reset on every restart. Fine for a first run,
            # but set SECRET_KEY in .env to keep logins across restarts.
            app_config["SECRET_KEY"] = secrets.token_hex(32)
            app_config["_EPHEMERAL_SECRET_KEY"] = True


class TestingConfig(BaseConfig):
    ENV_NAME = "testing"
    TESTING = True
    SECRET_KEY = "test-secret-key-not-for-production-use-0123456789"
    MONGO_DB_NAME = "athletiq_test"
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False
    ENABLE_SCHEMA_VALIDATION = False  # mongomock does not implement $jsonSchema
    AUTO_INIT_DB = True
    LOG_LEVEL = "WARNING"


class ProductionConfig(BaseConfig):
    ENV_NAME = "production"
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"
    AUTO_INIT_DB = _env_bool("AUTO_INIT_DB", False)

    @classmethod
    def validate(cls, app_config: dict) -> None:
        key = app_config.get("SECRET_KEY") or ""
        if len(key) < 32:
            raise RuntimeError("SECRET_KEY must be set to at least 32 characters in production.")
        if not app_config.get("MONGO_URI"):
            raise RuntimeError("MONGO_URI must be set in production.")


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name: str | None):
    name = (name or os.environ.get("APP_ENV") or "development").lower()
    if name not in CONFIG_BY_NAME:
        raise RuntimeError(f"Unknown APP_ENV '{name}'. Use one of: {', '.join(CONFIG_BY_NAME)}.")
    return CONFIG_BY_NAME[name]

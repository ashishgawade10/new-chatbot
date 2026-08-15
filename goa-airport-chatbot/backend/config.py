"""Application configuration, loaded from environment variables via .env."""

import os
from dotenv import load_dotenv

# Load .env from the project root regardless of current working directory.
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _resolve_database_url() -> str:
    """Resolves DATABASE_URL, making relative sqlite:/// paths absolute.

    A relative sqlite URL (e.g. sqlite:///instance/airport.db) is ambiguous -
    it depends on the process's current working directory at connect time,
    which breaks when scripts are run from a different folder. We always
    rewrite it to an absolute path under the project root instead. Non-sqlite
    URLs (e.g. postgresql://...) are used exactly as given.
    """
    raw = os.environ.get("DATABASE_URL", "").strip()
    default_path = os.path.join(BASE_DIR, "instance", "airport.db")

    if not raw:
        return f"sqlite:///{default_path}"

    if raw.startswith("sqlite:///") and not raw.startswith("sqlite:////"):
        rel = raw[len("sqlite:///"):]
        if rel != ":memory:" and not os.path.isabs(rel):
            abs_path = os.path.join(BASE_DIR, rel)
            return f"sqlite:///{abs_path}"
        return raw

    return raw


class Config:
    """Central config object. Every secret/key comes from the environment."""

    BASE_DIR = BASE_DIR

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    DEBUG = _bool(os.environ.get("DEBUG"), default=True)

    SQLALCHEMY_DATABASE_URI = _resolve_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "change_this_password")

    AVIATIONSTACK_API_KEY = os.environ.get("AVIATIONSTACK_API_KEY", "")
    OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
    MAPS_API_KEY = os.environ.get("MAPS_API_KEY", "")
    HOTEL_API_KEY = os.environ.get("HOTEL_API_KEY", "")

    AIRPORT_NAME = os.environ.get("AIRPORT_NAME", "Demo International Airport")
    AIRPORT_CODE = os.environ.get("AIRPORT_CODE", "DXA")
    AIRPORT_LAT = float(os.environ.get("AIRPORT_LAT", "0") or 0)
    AIRPORT_LON = float(os.environ.get("AIRPORT_LON", "0") or 0)

    # External API request timeout, in seconds. Never allow a hanging request.
    EXTERNAL_API_TIMEOUT = 6

    # How long (seconds) to cache external API responses in memory.
    WEATHER_CACHE_SECONDS = 600
    FLIGHT_CACHE_SECONDS = 60

    JWT_EXPIRY_HOURS = 12


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test-secret"

"""OpenWeather API wrapper.

Falls back cleanly when OPENWEATHER_API_KEY is not configured - the app must
never crash or hang because a key is missing.
"""

import time
import requests
from flask import current_app
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_cache = {"data": None, "expires": 0}


def is_configured() -> bool:
    return bool(current_app.config.get("OPENWEATHER_API_KEY"))


def get_current_weather():
    """Returns a dict describing weather, or a dict with 'error' if unavailable."""
    if not is_configured():
        return {"error": "Weather service is not configured."}

    now = time.time()
    if _cache["data"] and _cache["expires"] > now:
        return _cache["data"]

    lat = current_app.config.get("AIRPORT_LAT")
    lon = current_app.config.get("AIRPORT_LON")
    api_key = current_app.config["OPENWEATHER_API_KEY"]
    timeout = current_app.config.get("EXTERNAL_API_TIMEOUT", 6)

    try:
        resp = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"},
            timeout=timeout,
        )
        resp.raise_for_status()
        payload = resp.json()
        result = {
            "temperature_c": payload.get("main", {}).get("temp"),
            "feels_like_c": payload.get("main", {}).get("feels_like"),
            "humidity_pct": payload.get("main", {}).get("humidity"),
            "wind_speed_ms": payload.get("wind", {}).get("speed"),
            "condition": (payload.get("weather") or [{}])[0].get("description"),
        }
        _cache["data"] = result
        _cache["expires"] = now + current_app.config.get("WEATHER_CACHE_SECONDS", 600)
        return result
    except requests.RequestException as exc:
        logger.error("Weather API request failed: %s", exc)
        return {"error": "Live weather could not be retrieved right now."}

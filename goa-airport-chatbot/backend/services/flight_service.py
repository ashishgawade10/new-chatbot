"""Flight information: database first, AviationStack API second.

Never fabricates a flight status. If neither source has data, callers must
say so explicitly rather than guessing.
"""

import time
import requests
from flask import current_app
from backend.models import Flight
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_cache = {}  # flight_number -> {"data": ..., "expires": ts}


def is_configured() -> bool:
    return bool(current_app.config.get("AVIATIONSTACK_API_KEY"))


def get_flight_status(flight_number: str):
    """Returns (data_dict_or_None, source_str)."""
    flight_number = (flight_number or "").strip().upper()
    if not flight_number:
        return None, "none"

    # 1) Local database first (verified data).
    record = Flight.query.filter(Flight.flight_number.ilike(flight_number)).order_by(
        Flight.updated_at.desc()
    ).first()
    if record:
        return record.to_dict(), "database"

    # 2) Live API second, only if configured.
    if not is_configured():
        return None, "unconfigured"

    now = time.time()
    cached = _cache.get(flight_number)
    if cached and cached["expires"] > now:
        return cached["data"], "api_cache"

    try:
        resp = requests.get(
            "http://api.aviationstack.com/v1/flights",
            params={"access_key": current_app.config["AVIATIONSTACK_API_KEY"], "flight_iata": flight_number},
            timeout=current_app.config.get("EXTERNAL_API_TIMEOUT", 6),
        )
        resp.raise_for_status()
        payload = resp.json()
        results = payload.get("data") or []
        if not results:
            return None, "api_no_data"

        entry = results[0]
        data = {
            "flight_number": flight_number,
            "airline": (entry.get("airline") or {}).get("name"),
            "status": entry.get("flight_status"),
            "terminal": (entry.get("departure") or {}).get("terminal"),
            "gate": (entry.get("departure") or {}).get("gate"),
            "scheduled_departure": (entry.get("departure") or {}).get("scheduled"),
            "scheduled_arrival": (entry.get("arrival") or {}).get("scheduled"),
        }
        _cache[flight_number] = {
            "data": data,
            "expires": now + current_app.config.get("FLIGHT_CACHE_SECONDS", 60),
        }
        return data, "api"
    except requests.RequestException as exc:
        logger.error("Flight API request failed: %s", exc)
        return None, "api_error"

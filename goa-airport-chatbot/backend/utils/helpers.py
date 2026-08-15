"""Small shared helper functions."""

import math
import uuid


def new_session_id() -> str:
    return uuid.uuid4().hex


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    """Great-circle distance between two points, in kilometers."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return round(r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def success_response(message=None, **extra):
    payload = {"success": True}
    if message is not None:
        payload["message"] = message
    payload.update(extra)
    return payload


def error_response(code: str, message: str):
    return {"success": False, "error": {"code": code, "message": message}}

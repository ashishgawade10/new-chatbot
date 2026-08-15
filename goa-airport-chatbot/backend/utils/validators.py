"""Simple input validation helpers used across routes."""

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(email) and bool(EMAIL_RE.match(email.strip()))


def is_valid_password(password: str) -> bool:
    return bool(password) and len(password) >= 6


def require_fields(data: dict, fields: list):
    """Returns a list of missing/empty field names."""
    missing = []
    for field in fields:
        if data.get(field) in (None, "", []):
            missing.append(field)
    return missing

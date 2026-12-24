"""Form-field validators. Each returns an error message, or None when valid."""
from __future__ import annotations

import re

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9\s\-()]{6,18}$")
URL_RE = re.compile(r"^https?://[^\s/$.?#][^\s]*\.[^\s]{2,}$", re.I)


def required(value: str, field: str = "This field") -> str | None:
    if not value or not str(value).strip():
        return f"{field} is required."
    return None


def email(value: str, field: str = "Email") -> str | None:
    v = (value or "").strip()
    if not v:
        return f"{field} is required."
    if len(v) > 254 or not EMAIL_RE.match(v):
        return f"{field} must be a valid email address, like name@example.com."
    return None


def phone(value: str, field: str = "Phone") -> str | None:
    """Optional field: empty is fine, otherwise 7–15 digits."""
    v = (value or "").strip()
    if not v:
        return None
    digits = re.sub(r"\D", "", v)
    if not PHONE_RE.match(v) or not 7 <= len(digits) <= 15:
        return f"{field} must be a valid phone number, like +91 98765 43210."
    return None


def links(value: str, field: str = "Supporting links") -> str | None:
    """Optional: one or more http(s) links separated by spaces, commas or new lines."""
    parts = [p for p in re.split(r"[\s,]+", (value or "").strip()) if p]
    bad = [p for p in parts if not URL_RE.match(p)]
    if bad:
        return f"{field}: “{bad[0][:60]}” is not a full web address (start with https://)."
    return None


def max_len(value: str, limit: int, field: str) -> str | None:
    if value and len(value) > limit:
        return f"{field} is too long ({len(value)} characters, limit {limit})."
    return None


def choice(value: str, options: list[str], field: str) -> str | None:
    if value not in options:
        return f"{field}: please choose one option."
    return None


def collect_errors(*checks: str | None) -> list[str]:
    return [e for e in checks if e]

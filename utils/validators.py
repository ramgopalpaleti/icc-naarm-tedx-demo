"""Simple form-field validators."""
import re


def required(value: str, field: str = "This field") -> str | None:
    if not value or not value.strip():
        return f"{field} is required."
    return None


def email(value: str) -> str | None:
    if not value or not re.match(r"[^@]+@[^@]+\.[^@]+", value.strip()):
        return "Enter a valid email address."
    return None


def collect_errors(*checks) -> list[str]:
    return [e for e in checks if e]

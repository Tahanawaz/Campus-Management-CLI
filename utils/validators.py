"""Input validation helpers. Each returns the cleaned value or raises ValidationError."""

import re
from datetime import date, datetime

from utils.exceptions import ValidationError


def require_text(value, field):
    value = str(value).strip()
    if not value:
        raise ValidationError(f"{field} cannot be empty.")
    return value


def require_match(value, pattern, field, example):
    value = require_text(value, field).upper()
    if not re.fullmatch(pattern, value):
        raise ValidationError(f"Invalid {field}: '{value}' (example: {example}).")
    return value


def require_int(value, field, minimum, maximum):
    try:
        number = int(str(value).strip())
    except ValueError:
        raise ValidationError(f"{field} must be a whole number.") from None
    if not minimum <= number <= maximum:
        raise ValidationError(f"{field} must be between {minimum} and {maximum}.")
    return number


def require_number(value, field, minimum, maximum):
    try:
        number = float(str(value).strip())
    except ValueError:
        raise ValidationError(f"{field} must be a number.") from None
    if not minimum <= number <= maximum:
        raise ValidationError(f"{field} must be between {minimum} and {maximum}.")
    return number


def require_date(value, field="Date"):
    """Parse YYYY-MM-DD; future dates are not allowed."""
    try:
        parsed = datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{field} must look like 2026-01-31.") from None
    if parsed > date.today():
        raise ValidationError(f"{field} cannot be in the future.")
    return parsed.isoformat()


def require_email(value):
    value = require_text(value, "Email").lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        raise ValidationError(f"Invalid email: '{value}'.")
    return value


def require_choice(value, choices, field):
    value = require_text(value, field).lower()
    if value not in choices:
        raise ValidationError(f"{field} must be one of: {', '.join(choices)}.")
    return value

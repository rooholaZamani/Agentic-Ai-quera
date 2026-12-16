"""Booking and room references: digit normalization and deterministic extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
BOOKING_PATTERN = re.compile(r"(?<![A-Za-z0-9])B-([0-9]{3})(?![0-9])", re.IGNORECASE)
ROOM_PATTERN = re.compile(r"(?<![A-Za-z0-9])R-([0-9]{2})(?![0-9])", re.IGNORECASE)
_BOOKING_SHAPE = re.compile(r"B-[0-9]{3}")
_ROOM_SHAPE = re.compile(r"R-[0-9]{2}")


@dataclass
class References:
    booking_ids: list[str] = field(default_factory=list)
    room_ids: list[str] = field(default_factory=list)


def normalize_digits(text: str) -> str:
    """Persian (۰–۹) and Arabic-Indic (٠–٩) digits become ASCII digits. Nothing else changes."""
    return text.translate(_DIGITS)


def canonical_reference(value: object) -> str | None:
    """Canonical form of a reference proposed by the model: trimmed, ASCII digits, upper case."""
    if not isinstance(value, str):
        return None
    cleaned = normalize_digits(value).strip().upper()
    return cleaned or None


def is_booking_id(value: str | None) -> bool:
    return value is not None and _BOOKING_SHAPE.fullmatch(value) is not None


def is_room_id(value: str | None) -> bool:
    return value is not None and _ROOM_SHAPE.fullmatch(value) is not None


def _distinct(pattern: re.Pattern, prefix: str, text: str) -> list[str]:
    found: list[str] = []
    for match in pattern.finditer(text):
        ref = f"{prefix}-{match.group(1)}"
        if ref not in found:
            found.append(ref)
    return found


def extract_references(message: str) -> References:
    """Distinct canonical references written in the message, in order of first appearance."""
    text = normalize_digits(message or "")
    return References(_distinct(BOOKING_PATTERN, "B", text), _distinct(ROOM_PATTERN, "R", text))

"""Booking and room references: digit normalization and deterministic extraction.

A booking reference is `B-` and three digits, a room reference is `R-` and two digits. The digits
may be ASCII, Persian or Arabic-Indic, and the letter may be upper or lower case.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re

from typeguard import value


@dataclass
class References:
    booking_ids: list[str] = field(default_factory=list)
    room_ids: list[str] = field(default_factory=list)


def normalize_digits(text: str) -> str:
    """Persian and Arabic-Indic digits become ASCII digits. Nothing else changes."""
    # TODO: implement
    # raise NotImplementedError
    _DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    return text.translate(_DIGITS)


def canonical_reference(value: object) -> str | None:
    """Canonical form of a reference proposed by the model (see the statement)."""
    #   #  TODO: implement
    # raise NotImplementedError
    _BOOKING_FULL = re.compile(r"B-[0-9]{3}")
    _ROOM_FULL = re.compile(r"R-[0-9]{2}")
    if not isinstance(value, str):
        return None
    text = normalize_digits(value).strip().upper()
    if _BOOKING_FULL.fullmatch(text) or _ROOM_FULL.fullmatch(text):
        return text
    return None


def is_booking_id(value: str | None) -> bool:
    # # TODO: implement
    # raise NotImplementedError
    canon = canonical_reference(value)
    return canon is not None and canon.startswith("B-")

def is_room_id(value: str | None) -> bool:
    # # TODO: implement
    # raise NotImplementedError
    canon = canonical_reference(value)
    return canon is not None and canon.startswith("R-")

def extract_references(message: str) -> References:
    """Distinct canonical references written in the message, in order of first appearance."""
    # # TODO: implement
    # raise NotImplementedError
    text = normalize_digits(message or "")
    _BOOKING = re.compile(r"(?<![A-Za-z0-9])B-([0-9]{3})(?![0-9])", re.IGNORECASE)
    _ROOM = re.compile(r"(?<![A-Za-z0-9])R-([0-9]{2})(?![0-9])", re.IGNORECASE)
    bookings = list(dict.fromkeys(f"B-{m.group(1)}" for m in _BOOKING.finditer(text)))
    rooms = list(dict.fromkeys(f"R-{m.group(1)}" for m in _ROOM.finditer(text)))
    return References(bookings, rooms)
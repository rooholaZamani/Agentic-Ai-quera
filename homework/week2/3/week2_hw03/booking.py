"""The week-1 booking lookup and the week-2 guest-approval flags, as one adapter. Provided: do not edit.

    lookup_booking("B-140") -> Booking(booking_id, room_id, status, host_listed, starts_at_local, guest_approval)
    scoped_question(case)   -> ScopedQuestion: the question with its date, its room scope and booking facts

A case that names a booking takes its room scope from the booking record, not from the question.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from .config import DATA


@dataclass(frozen=True)
class Booking:
    booking_id: str
    room_id: str
    status: str
    host_listed: bool
    starts_at_local: str
    guest_approval: bool


@dataclass(frozen=True)
class ScopedQuestion:
    case_id: str
    question: str
    as_of: str
    scope: str
    booking: Booking | None = None

    def booking_line(self) -> str:
        b = self.booking
        if b is None:
            return "ندارد"
        approval = "ثبت شده" if b.guest_approval else "ثبت نشده"
        host = "دارد" if b.host_listed else "ندارد"
        return f"{b.booking_id} در اتاق {b.room_id}، وضعیت {b.status}، میزبان ثبت‌شده {host}، مجوز هماهنگی مهمان {approval}"


class BookingNotFound(KeyError):
    pass


_BOOKINGS: dict[str, Booking] | None = None


def load_bookings(path=None) -> dict[str, Booking]:
    data = json.loads((path or DATA / "bookings.json").read_text(encoding="utf-8"))
    return {b["booking_id"]: Booking(**b) for b in data["bookings"]}


def lookup_booking(booking_id: str, bookings: dict[str, Booking] | None = None) -> Booking:
    global _BOOKINGS
    if bookings is None:
        if _BOOKINGS is None:
            _BOOKINGS = load_bookings()
        bookings = _BOOKINGS
    if booking_id not in bookings:
        raise BookingNotFound(booking_id)
    return bookings[booking_id]


def scoped_question(case: dict, bookings: dict[str, Booking] | None = None) -> ScopedQuestion:
    booking = lookup_booking(case["booking_id"], bookings) if case.get("booking_id") else None
    scope = booking.room_id if booking else case["scope"]
    return ScopedQuestion(case["case_id"], case["question"], case["as_of"], scope, booking)

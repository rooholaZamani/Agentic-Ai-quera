"""Public contracts of the two tools: typed arguments, typed results and precise descriptions."""

from __future__ import annotations

from pydantic import BaseModel

BOOKING_ID = r"^B-[0-9]{3}$"
ROOM_ID = r"^R-[0-9]{2}$"
RULE_ID = r"^RR-[0-9]{2}-[A-Z]+$"
HHMM = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"
TEHRAN_TIME = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+03:30$"
KIND_FOR_TOPIC = {"guest_access": "guest_limit", "equipment": "equipment_list", "access_hours": "local_hours"}


class GetBookingArgs(BaseModel):
    # TODO: the argument of get_booking
    pass


class GetRoomRulesArgs(BaseModel):
    # TODO: the arguments of get_room_rules
    pass


class BookingResult(BaseModel):
    # TODO: a booking record as the backend must return it
    pass


class RuleResult(BaseModel):
    # TODO: a rule record, with the three typed rule kinds
    pass


GET_BOOKING_DESCRIPTION = ""  # TODO: write a precise description
GET_ROOM_RULES_DESCRIPTION = ""  # TODO: write a precise description

CONTRACTS = {
    "get_booking": (GetBookingArgs, BookingResult, GET_BOOKING_DESCRIPTION),
    "get_room_rules": (GetRoomRulesArgs, RuleResult, GET_ROOM_RULES_DESCRIPTION),
}


def export_tool_schemas() -> dict:
    # TODO: implement
    raise NotImplementedError

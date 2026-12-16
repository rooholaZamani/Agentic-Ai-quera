"""Public contracts of the two tools: typed arguments, typed results and precise descriptions."""

from __future__ import annotations

from pydantic import BaseModel
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .schema import Topic


BOOKING_ID = r"^B-[0-9]{3}$"
ROOM_ID = r"^R-[0-9]{2}$"
RULE_ID = r"^RR-[0-9]{2}-[A-Z]+$"
HHMM = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"
TEHRAN_TIME = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+03:30$"
KIND_FOR_TOPIC = {"guest_access": "guest_limit", "equipment": "equipment_list", "access_hours": "local_hours"}


class _Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Result(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class GetBookingArgs(_Args):
    booking_id: str = Field(pattern=BOOKING_ID, description="Booking id: B- plus three digits, e.g. B-104.")


class GetRoomRulesArgs(_Args):
    room_id: str = Field(pattern=ROOM_ID, description="Room id: R- plus two digits, e.g. R-17. Never a booking id.")
    topic: Topic = Field(description="Which rule to read: guest_access, equipment or access_hours.")


class BookingResult(_Result):
    booking_id: str = Field(pattern=BOOKING_ID)
    room_id: str = Field(pattern=ROOM_ID)
    status: Literal["active", "cancelled"]
    host_listed: bool
    starts_at_local: str = Field(pattern=TEHRAN_TIME)


class GuestLimitRule(_Result):
    kind: Literal["guest_limit"]
    max_guests: int = Field(ge=0)
    requires_host: bool


class EquipmentListRule(_Result):
    kind: Literal["equipment_list"]
    items: list[str]


class LocalHoursRule(_Result):
    kind: Literal["local_hours"]
    opens_at: str = Field(pattern=HHMM)
    closes_at: str = Field(pattern=HHMM)

    @model_validator(mode="after")
    def _opens_before_closes(self):
        if self.opens_at >= self.closes_at:
            raise ValueError("opens_at must be earlier than closes_at")
        return self


class RuleResult(_Result):
    rule_id: str = Field(pattern=RULE_ID)
    room_id: str = Field(pattern=ROOM_ID)
    topic: Topic
    rule: Annotated[Union[GuestLimitRule, EquipmentListRule, LocalHoursRule], Field(discriminator="kind")]

    @model_validator(mode="after")
    def _kind_matches_topic(self):
        if self.rule.kind != KIND_FOR_TOPIC[self.topic]:
            raise ValueError("rule kind does not match topic")
        return self


GET_BOOKING_DESCRIPTION = (
    "Fetch one existing booking by booking_id in the format B- followed by exactly three digits (e.g. B-104). "
    "Call get_booking first for any question about a specific "
    "booking. Returns room_id, status, host_listed and starts_at_local. Do not call it when the booking id is "
    "missing or ambiguous, and never pass a room id."
)
GET_ROOM_RULES_DESCRIPTION = (
    "Fetch one room's rule by room_id in the format R- followed by exactly two digits (e.g. R-17) and topic "
    "(guest_access, equipment or access_hours). For general room questions use the room the user named. "
    "For booking questions, call get_booking first and use the room_id returned by get_booking. Do not call it "
    "when the room is missing, and never guess a room from a booking id."
)


CONTRACTS = {
    "get_booking": (GetBookingArgs, BookingResult, GET_BOOKING_DESCRIPTION),
    "get_room_rules": (GetRoomRulesArgs, RuleResult, GET_ROOM_RULES_DESCRIPTION),
}


def export_tool_schemas() -> dict:
    return {"tools": [
        {"name": name, "description": description,
         "args_schema": args.model_json_schema(), "result_schema": result.model_json_schema()}
        for name, (args, result, description) in CONTRACTS.items()
    ]}

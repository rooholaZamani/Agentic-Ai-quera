"""Public contracts of the two tools: typed arguments, typed results and precise descriptions."""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .schema import Topic

BOOKING_ID = r"^B-[0-9]{3}$"
ROOM_ID = r"^R-[0-9]{2}$"
RULE_ID = r"^RR-[0-9]{2}-[A-Z]+$"
HHMM = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"
TEHRAN_TIME = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+03:30$"
KIND_FOR_TOPIC = {"guest_access": "guest_limit", "equipment": "equipment_list", "access_hours": "local_hours"}


class GetBookingArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    booking_id: str = Field(pattern=BOOKING_ID, description=(
        "Canonical booking id copied from the verified request: B- and three ASCII digits, e.g. B-104. "
        "Never a room id and never a guess."))


class GetRoomRulesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    room_id: str = Field(pattern=ROOM_ID, description=(
        "Canonical room id: R- and two ASCII digits, e.g. R-17. For a booking question, use the room_id "
        "returned by get_booking."))
    topic: Topic = Field(description="Exactly one of guest_access, equipment, access_hours.")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class BookingResult(_Strict):
    booking_id: str = Field(pattern=BOOKING_ID)
    room_id: str = Field(pattern=ROOM_ID)
    status: Literal["active", "cancelled"]
    host_listed: bool
    starts_at_local: str = Field(pattern=TEHRAN_TIME)


class GuestLimit(_Strict):
    kind: Literal["guest_limit"]
    max_guests: int = Field(ge=0)
    requires_host: bool


class EquipmentList(_Strict):
    kind: Literal["equipment_list"]
    items: list[str]


class LocalHours(_Strict):
    kind: Literal["local_hours"]
    opens_at: str = Field(pattern=HHMM)
    closes_at: str = Field(pattern=HHMM)

    @model_validator(mode="after")
    def _opens_before_closes(self) -> "LocalHours":
        if self.opens_at >= self.closes_at:
            raise ValueError("opens_at must be earlier than closes_at")
        return self


Rule = Annotated[Union[GuestLimit, EquipmentList, LocalHours], Field(discriminator="kind")]


class RuleResult(_Strict):
    rule_id: str = Field(pattern=RULE_ID)
    room_id: str = Field(pattern=ROOM_ID)
    topic: Topic
    rule: Rule

    @model_validator(mode="after")
    def _kind_matches_topic(self) -> "RuleResult":
        if KIND_FOR_TOPIC[self.topic] != self.rule.kind:
            raise ValueError(f"a {self.topic} rule cannot be of kind {self.rule.kind}")
        return self


GET_BOOKING_DESCRIPTION = (
    "Fetch one existing booking by its canonical id (B- and three digits, e.g. B-104). "
    "Returns booking_id, room_id, status (active or cancelled), host_listed and starts_at_local in Asia/Tehran time. "
    "Call this first for any question about a specific booking: the room_id it returns is the only room you may "
    "look up next. Never pass a room id or a guessed booking id."
)
GET_ROOM_RULES_DESCRIPTION = (
    "Fetch the rule of one room for one topic. room_id is R- and two digits (e.g. R-17); topic is exactly one of "
    "guest_access, equipment or access_hours. Returns rule_id and a typed rule. For a general room question use the "
    "room the user named; for a booking question use the room_id returned by get_booking. "
    "Do not call it when the room or the topic is unknown."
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

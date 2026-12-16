"""App-side routing prerequisites for the first model turn."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from .config import TOOL_NAMES
from .schema import IntakeRecord


class RouteDecision(BaseModel):
    action: Literal["dispatch", "clarify", "no_call", "reject"]
    reason: str | None = None
    call: dict | None = None


def check_route(record: IntakeRecord | dict, proposal: dict | None) -> RouteDecision:
    if isinstance(record, dict):
        record = IntakeRecord.model_validate(record)
    if record.missing_fields:
        return RouteDecision(action="clarify", reason="MISSING_REFERENCE")
    if record.intent == "other":
        return RouteDecision(action="no_call", reason="OTHER_INTENT")
    if proposal is None:
        return RouteDecision(action="no_call", reason="NO_PROPOSAL")
    name = proposal.get("name")
    args = proposal.get("args") if isinstance(proposal.get("args"), dict) else {}
    if name not in TOOL_NAMES:
        return RouteDecision(action="dispatch", call=proposal)
    if record.intent in ("booking_status", "booking_policy"):
        if name != "get_booking":
            return RouteDecision(action="reject", reason="BOOKING_FIRST")
        if args.get("booking_id") != record.booking_id:
            return RouteDecision(action="reject", reason="UNVERIFIED_ARGUMENT")
        return RouteDecision(action="dispatch", call=proposal)
    if name != "get_room_rules":
        return RouteDecision(action="reject", reason="WRONG_TOOL")
    if args.get("room_id") != record.room_id or args.get("topic") != record.topic:
        return RouteDecision(action="reject", reason="UNVERIFIED_ARGUMENT")
    return RouteDecision(action="dispatch", call=proposal)

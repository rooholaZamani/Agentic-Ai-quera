"""The final answer: its schema, its validation against this run's facts, and its rendering."""

from __future__ import annotations
import json

from pydantic import BaseModel

from .agent_types import Facts, Resolution
from .schema import IntakeRecord
from typing import Literal
from pydantic import ConfigDict, Field, ValidationError
from .policy import decide

class FinalAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["decision", "booking_status", "rule_info"]
    decision: Literal["allowed", "denied", "unknown"] | None = None
    evidence_ids: list[str]
    message: str = ""


def parse_final_answer(text: str | None) -> FinalAnswer | None:
    if not text or not text.strip():
        return None
    try:
        data = json.loads(text.strip())
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    try:
        return FinalAnswer.model_validate(data)
    except ValidationError:
        return None


def validate_resolution(answer: FinalAnswer, intake: IntakeRecord | dict, facts: Facts) -> Resolution | None:
    record = IntakeRecord.model_validate(intake) if isinstance(intake, dict) else intake
    booking, rule = facts.booking, facts.rule
    if record.intent == "booking_status":
        if booking is None or answer.kind != "booking_status" or answer.decision is not None:
            return None
        kind, decision, reason, evidence = "booking_status", None, None, [booking["booking_id"]]
    elif record.intent == "room_rules":
        if rule is not None:
            if answer.kind != "rule_info" or answer.decision is not None:
                return None
            kind, decision, reason, evidence = "rule_info", None, None, [rule["rule_id"]]
        elif facts.rule_missing:
            if answer.kind != "decision" or answer.decision != "unknown":
                return None
            kind, decision, reason, evidence = "decision", "unknown", "RULE_NOT_FOUND", []
        else:
            return None
    elif record.intent == "booking_policy":
        if booking is None:
            return None
        if booking["status"] != "cancelled" and rule is None and not facts.rule_missing:
            return None  # the rule was never fetched
        decision, reason = decide(booking, rule)
        if answer.kind != "decision" or answer.decision != decision:
            return None
        evidence = [booking["booking_id"]]
        if rule is not None:
            evidence.append(rule["rule_id"])
        kind = "decision"
    else:
        return None
    if sorted(answer.evidence_ids) != sorted(evidence):
        return None
    resolution = Resolution(kind=kind, decision=decision, decision_reason=reason,
                            evidence_ids=evidence, message="")
    resolution.message = render_message(resolution, facts)
    return resolution



_REASONS = {
    "BOOKING_CANCELLED": "این رزرو لغو شده است.",
    "GUESTS_NOT_ALLOWED": "ورود مهمان به این اتاق مجاز نیست.",
    "HOST_REQUIRED": "برای این رزرو میزبان ثبت نشده است.",
    "GUEST_ALLOWED": "می‌توانید مهمان همراه داشته باشید.",
    "WITHIN_HOURS": "زمان رزرو در ساعات مجاز اتاق است.",
    "OUTSIDE_HOURS": "زمان رزرو خارج از ساعات مجاز اتاق است.",
    "EQUIPMENT_AVAILABLE": "اتاق تجهیزات دارد.",
    "NO_EQUIPMENT": "اتاق تجهیزاتی ندارد.",
    "RULE_NOT_FOUND": "قانونی برای این اتاق و موضوع ثبت نشده است.",
}


def _describe(body: dict) -> str:
    if body["kind"] == "guest_limit":
        host = "و حضور میزبان لازم است" if body["requires_host"] else "و میزبان لازم نیست"
        return f"حداکثر {body['max_guests']} مهمان {host}."
    if body["kind"] == "local_hours":
        return f"ساعت مجاز از {body['opens_at']} تا {body['closes_at']} است."
    return "تجهیزات اتاق: " + ("، ".join(body["items"]) or "هیچ") + "."


def render_message(resolution: Resolution, facts: Facts) -> str:
    if resolution.kind == "decision":
        message = _REASONS[resolution.decision_reason]
    elif resolution.kind == "booking_status":
        b = facts.booking
        state = "فعال" if b["status"] == "active" else "لغو شده"
        message = f"رزرو {b['booking_id']} در وضعیت «{state}» است."
    else:
        message = _describe(facts.rule["rule"])
    if resolution.evidence_ids:
        message += " شواهد: " + "، ".join(resolution.evidence_ids) + "."
    return message


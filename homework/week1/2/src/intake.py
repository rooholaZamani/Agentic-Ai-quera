"""From one user message to a typed intake outcome."""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from .config import MAX_INPUT_TOKENS
from .references import canonical_reference, extract_references, is_booking_id, is_room_id
from .schema import (
    FIELD_ORDER,
    INTENTS,
    REQUIRED_FIELDS,
    ContextLimitExceeded,
    IntakeAccepted,
    IntakeOutcome,
    IntakeRecord,
    IntakeRejected,
    ModelIntake,
    PromptBuild,
)
from .tokens import message_tokens

_FENCE = re.compile(r"^```(?:json)?[ \t]*\n?(.*?)\n?```$", re.DOTALL | re.IGNORECASE)


def _short(error: ValidationError) -> str:
    first = error.errors()[0]
    where = ".".join(str(p) for p in first.get("loc", ())) or "value"
    return f"{where}: {first.get('msg', 'invalid')}"


def parse_model_output(text: str | None) -> ModelIntake | IntakeRejected:
    """Raw model text -> ModelIntake, or a typed rejection. Never raises."""
    if text is None or not text.strip():
        return IntakeRejected(reason="invalid_json", detail="empty output")
    body = text.strip()
    fenced = _FENCE.match(body)
    if fenced:
        body = fenced.group(1).strip()
    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        return IntakeRejected(reason="invalid_json", detail=str(exc))
    if not isinstance(data, dict):
        return IntakeRejected(reason="schema_invalid", detail="the output is not a JSON object")
    intent = data.get("intent")
    if isinstance(intent, str) and intent not in INTENTS:
        return IntakeRejected(reason="unsupported_intent", detail=intent)
    try:
        parsed = ModelIntake.model_validate(data)
    except ValidationError as exc:
        return IntakeRejected(reason="schema_invalid", detail=_short(exc))
    booking = canonical_reference(parsed.booking_id)
    room = canonical_reference(parsed.room_id)
    if is_room_id(booking) or is_booking_id(room):
        return IntakeRejected(reason="contradictory_fields", detail="a reference sits in the wrong field")
    if parsed.intent == "other" and any(v is not None for v in (parsed.booking_id, parsed.room_id, parsed.topic)):
        return IntakeRejected(reason="contradictory_fields", detail="intent other carries booking, room or topic")
    return parsed


def _verified(candidate: str | None, found: list[str]) -> str | None:
    return candidate if candidate is not None and len(found) == 1 and candidate == found[0] else None


def validate_intake(parsed: ModelIntake, message: str) -> IntakeRecord:
    """Accept only what the message itself supports, then derive missing_fields in code."""
    refs = extract_references(message)
    required = REQUIRED_FIELDS[parsed.intent]
    booking = room = topic = None
    if "booking_id" in required:
        booking = _verified(canonical_reference(parsed.booking_id), refs.booking_ids)
    if "room_id" in required:
        room = _verified(canonical_reference(parsed.room_id), refs.room_ids)
    if "topic" in required:
        topic = parsed.topic
    values = {"booking_id": booking, "room_id": room, "topic": topic}
    missing = [f for f in FIELD_ORDER if f in required and values[f] is None]
    return IntakeRecord(intent=parsed.intent, booking_id=booking, room_id=room, topic=topic, missing_fields=missing)


def build_prompt(system_prompt: str, message: str, history: list[dict] | tuple = (),
                 max_input_tokens: int = MAX_INPUT_TOKENS) -> PromptBuild | ContextLimitExceeded:
    """System prompt + the most recent history that fits + the user message, within the budget."""
    system = {"role": "system", "content": system_prompt}
    user = {"role": "user", "content": message}
    essential = message_tokens([system, user])
    if essential > max_input_tokens:
        return ContextLimitExceeded(required_tokens=essential, limit=max_input_tokens)
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    kept: list[dict] = []
    for turn in reversed(history):
        if message_tokens([system, turn, *kept, user]) > max_input_tokens:
            break
        kept.insert(0, turn)
    messages = [system, *kept, user]
    return PromptBuild(messages=messages, input_tokens=message_tokens(messages),
                       kept_history=len(kept), dropped_history=len(history) - len(kept))


def run_intake(client, system_prompt: str, message: str, *, case_id: str, prompt_version: str,
               history: list[dict] | tuple = ()) -> tuple[IntakeOutcome, object | None]:
    """Build the prompt, call the model once and turn the answer into an outcome."""
    prompt = build_prompt(system_prompt, message, history)
    if isinstance(prompt, ContextLimitExceeded):
        return prompt, None
    call = client.complete(prompt.messages, case_id=case_id, prompt_version=prompt_version)
    parsed = parse_model_output(call.text)
    if isinstance(parsed, IntakeRejected):
        return parsed, call
    return IntakeAccepted(record=validate_intake(parsed, message)), call

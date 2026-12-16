"""From one user message to a typed intake outcome."""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from .config import MAX_INPUT_TOKENS
from .references import canonical_reference, extract_references, is_booking_id, is_room_id
from .schema import (FIELD_ORDER, REQUIRED_FIELDS, INTENTS, ContextLimitExceeded, IntakeAccepted, IntakeOutcome,
                     IntakeRecord, IntakeRejected, ModelIntake, PromptBuild)
from .tokens import message_tokens

_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL | re.IGNORECASE)


def _reject(reason: str, detail: str = "") -> IntakeRejected:
    return IntakeRejected(reason=reason, detail=detail)


def parse_model_output(text: str | None) -> ModelIntake | IntakeRejected:
    """Raw model text -> ModelIntake, or a typed rejection. Never raises."""
    if not isinstance(text, str) or not text.strip():
        return _reject("invalid_json", "empty output")
    body = text.strip()
    fenced = _FENCE.fullmatch(body)
    if fenced:
        body = fenced.group(1).strip()

    try:
        data = json.loads(body)
    except (ValueError, RecursionError) as exc:
        return _reject("invalid_json", str(exc)[:200])
    if not isinstance(data, dict):
        return _reject("schema_invalid", "top-level JSON value must be an object")
    if isinstance(data.get("intent"), str) and data["intent"] not in INTENTS:
        return _reject("unsupported_intent", f"unknown intent {data['intent']!r}")
    try:
        parsed = ModelIntake.model_validate(data)
    except ValidationError as exc:
        return _reject("schema_invalid", f"{exc.error_count()} validation error(s)")
    if (is_room_id(parsed.booking_id) or is_booking_id(parsed.room_id)
            or (parsed.intent == "other" and any(v is not None for v in
                (parsed.booking_id, parsed.room_id, parsed.topic)))):
        return _reject("contradictory_fields", "a room reference is in booking_id or a booking reference in room_id")
    return parsed


def _verified(value: str | None, found: list[str], check) -> str | None:
    """Keep a model-proposed reference only if it is the single reference written in the message."""
    canon = canonical_reference(value)
    if canon is not None and check(canon) and found == [canon]:
        return canon
    return None


def validate_intake(parsed: ModelIntake, message: str) -> IntakeRecord:
    """Accept only what the message itself supports, then derive missing_fields in code."""
    refs = extract_references(message)
    required = REQUIRED_FIELDS[parsed.intent]
    booking_id = _verified(parsed.booking_id, refs.booking_ids, is_booking_id) if "booking_id" in required else None
    room_id = _verified(parsed.room_id, refs.room_ids, is_room_id) if "room_id" in required else None
    topic = parsed.topic if "topic" in required else None
    values = {"booking_id": booking_id, "room_id": room_id, "topic": topic}
    missing = [f for f in FIELD_ORDER if f in required and values[f] is None]
    return IntakeRecord(intent=parsed.intent, booking_id=booking_id, room_id=room_id,
                        topic=topic, missing_fields=missing)


def build_prompt(system_prompt: str, message: str, history: list[dict] | tuple = (),
                 max_input_tokens: int = MAX_INPUT_TOKENS) -> PromptBuild | ContextLimitExceeded:
    """System prompt + the most recent history that fits + the user message, within the budget."""
    system = {"role": "system", "content": system_prompt}
    user = {"role": "user", "content": message}
    required = message_tokens([system, user])
    if required > max_input_tokens:
        return ContextLimitExceeded(required_tokens=required, limit=max_input_tokens)

    history = list(history)
    kept: list[dict] = []
    for item in reversed(history):                      # newest first
        turn = {"role": item["role"], "content": item["content"]}
        if message_tokens([system, turn, *kept, user]) > max_input_tokens:
            break                                       # keep a contiguous recent suffix
        kept.insert(0, turn)
    messages = [system, *kept, user]
    return PromptBuild(messages=messages, input_tokens=message_tokens(messages),
                       kept_history=len(kept), dropped_history=len(history) - len(kept))


def run_intake(client, system_prompt: str, message: str, *, case_id: str, prompt_version: str,
               history: list[dict] | tuple = ()) -> tuple[IntakeOutcome, object | None]:
    """Build the prompt, call the model once and turn the answer into an outcome."""
    build = build_prompt(system_prompt, message, history)
    if isinstance(build, ContextLimitExceeded):
        return build, None                               # never call the model
    call = client.complete(build.messages, case_id=case_id, prompt_version=prompt_version)
    parsed = parse_model_output(call.text)
    if isinstance(parsed, IntakeRejected):
        return parsed, call
    return IntakeAccepted(record=validate_intake(parsed, message)), call

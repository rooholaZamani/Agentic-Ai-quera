"""Course settings for the bounded-agent exercise. Provided: do not edit."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVIDENCE = ROOT / "evidence"

COHORT_MODEL = "openai/gpt-5.4-nano"
MAX_INPUT_TOKENS = 2400
MAX_OUTPUT_TOKENS = 512
MAX_RESULT_TOKENS = 120
MAX_MODEL_TURNS = 4
MAX_TOOL_ATTEMPTS = 3

TOOL_NAMES = ("get_booking", "get_room_rules")
ERROR_CODES = ("INVALID_ARGUMENTS", "UNKNOWN_TOOL", "NOT_FOUND", "INVALID_RESULT", "TEMPORARY_FAILURE")

AGENT_SYSTEM_PROMPT = """You are the booking assistant of a campus booking desk.
The user message is a validated intake record as JSON. Use the tools to fetch the facts you need,
with at most one tool call per turn.
- For booking_status and booking_policy, call get_booking first with the record's booking_id.
- For booking_policy, then call get_room_rules with the room_id returned by get_booking and the record's topic.
- For room_rules, call get_room_rules with the record's room_id and topic.
When you have the facts, reply with one JSON object and no tool call:
{"kind": "decision" | "booking_status" | "rule_info", "decision": "allowed" | "denied" | "unknown" | null,
 "evidence_ids": [ids you actually received], "message": "short Persian answer"}
Use kind "decision" for booking_policy (and for a room_rules question whose rule does not exist),
"booking_status" for booking_status and "rule_info" for room_rules. A missing rule means "unknown"."""


def gateway_env() -> dict[str, str]:
    """COURSE_API_BASE_URL, COURSE_API_KEY and COURSE_MODEL from the environment or a local .env file."""
    env = dict(os.environ)
    dotenv = ROOT / ".env"
    if dotenv.exists():
        for line in dotenv.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() and not key.strip().startswith("#"):
                env.setdefault(key.strip(), value.strip())
    missing = [k for k in ("COURSE_API_BASE_URL", "COURSE_API_KEY", "COURSE_MODEL") if not env.get(k)]
    if missing:
        raise RuntimeError(f"live mode needs these settings: {', '.join(missing)} (see .env.example)")
    return {k: env[k] for k in ("COURSE_API_BASE_URL", "COURSE_API_KEY", "COURSE_MODEL")}

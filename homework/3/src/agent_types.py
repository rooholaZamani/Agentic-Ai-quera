"""Typed results of one agent run. Provided: do not edit."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .trace_schema import TraceEvent

StopReason = Literal["ANSWERED", "CLARIFICATION_REQUIRED", "RECORD_NOT_FOUND", "TOOL_FAILURE", "INVALID_PROPOSAL",
                     "REPEATED_CALL", "INVALID_ANSWER", "UNSUPPORTED_ANSWER", "PROVIDER_FAILURE", "TOOL_LIMIT",
                     "TURN_LIMIT"]
RunStatus = Literal["answered", "clarification", "safe_failure"]
RejectReason = Literal["MULTIPLE_CALLS", "UNKNOWN_TOOL", "INVALID_ARGUMENTS", "BINDING_VIOLATION", "REPEATED_CALL"]


def status_for(reason: str) -> str:
    return {"ANSWERED": "answered", "CLARIFICATION_REQUIRED": "clarification"}.get(reason, "safe_failure")


class Limits(BaseModel):
    max_model_turns: int = 4
    max_tool_attempts: int = 3


class Facts(BaseModel):
    """What this run has actually received from the tools."""

    booking: dict | None = None
    rule: dict | None = None
    rule_missing: bool = False


class Resolution(BaseModel):
    kind: Literal["decision", "booking_status", "rule_info"]
    decision: Literal["allowed", "denied", "unknown"] | None = None
    decision_reason: str | None = None
    evidence_ids: list[str]
    message: str


class RunResult(BaseModel):
    case_id: str
    mode: str
    status: RunStatus
    reason: StopReason
    resolution: Resolution | None = None
    model_turns: int
    tool_attempts: int
    proposals_rejected: int
    tool_sequence: list[str]
    elapsed_ms: float
    usage: dict | None = None
    events: list[TraceEvent] = Field(default_factory=list)

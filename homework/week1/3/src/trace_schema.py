"""The trace event schema. Provided: do not edit.

One run is a list of events with seq 0, 1, 2, ... that starts with run_start and ends with
terminal. Times come from the run's clock and never go backwards.

    event             required fields (besides case_id, seq, type, t_ms)
    run_start         -
    model_turn        turn (usage when the model reported it)
    tool_proposal     turn, call_id, tool, args
    proposal_rejected turn, call_id, tool, reason
    tool_attempt      turn, call_id, tool, attempt (1, 2, 3 across the run)
    tool_result       turn, call_id, tool, status ("ok" or an error code)
    final_answer      turn, status ("valid" or "invalid")
    terminal          status (answered, clarification, safe_failure), reason (a stop reason)
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EventType = Literal["run_start", "model_turn", "tool_proposal", "proposal_rejected", "tool_attempt",
                    "tool_result", "final_answer", "terminal"]

REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "run_start": (),
    "model_turn": ("turn",),
    "tool_proposal": ("turn", "call_id", "tool", "args"),
    "proposal_rejected": ("turn", "call_id", "tool", "reason"),
    "tool_attempt": ("turn", "call_id", "tool", "attempt"),
    "tool_result": ("turn", "call_id", "tool", "status"),
    "final_answer": ("turn", "status"),
    "terminal": ("status", "reason"),
}


class TraceEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    seq: int = Field(ge=0)
    type: EventType
    t_ms: float = Field(ge=0)
    turn: int | None = None
    call_id: str | None = None
    tool: str | None = None
    args: dict | None = None
    attempt: int | None = None
    status: str | None = None
    reason: str | None = None
    usage: dict | None = None


def check_run(events: list[TraceEvent]) -> list[str]:
    """Structural problems of one run's events (empty list when the trace is well formed)."""
    problems = []
    if not events:
        return ["no events"]
    if events[0].type != "run_start" or events[-1].type != "terminal":
        problems.append("a run starts with run_start and ends with terminal")
    for i, event in enumerate(events):
        if event.seq != i:
            problems.append(f"seq {event.seq} at position {i}")
        missing = [f for f in REQUIRED_FIELDS[event.type] if getattr(event, f) is None]
        if missing:
            problems.append(f"{event.type} #{event.seq} misses {missing}")
        if i and event.t_ms < events[i - 1].t_ms:
            problems.append(f"time goes backwards at seq {event.seq}")
    if len({e.case_id for e in events}) != 1:
        problems.append("one run has one case_id")
    return problems

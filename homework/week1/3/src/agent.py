"""The bounded LangChain loop: one tool call per turn, explicit budgets, a typed result."""

from __future__ import annotations

from .agent_types import Limits, RunResult



import json

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from .agent_types import Facts, Limits, RunResult, status_for
from .config import AGENT_SYSTEM_PROMPT, TOOL_NAMES
from .contracts import CONTRACTS
from .resolution import parse_final_answer, validate_resolution
from .routing import check_route
from .schema import IntakeRecord
from .tools import build_tools
from .trace_schema import TraceEvent

class _Run:
    """Mutable state of one run: counters + trace events."""

    def __init__(self, case_id, clock, mode):
        self.case_id, self.clock, self.mode = case_id, clock, mode
        self.start = clock.now_ms()
        self.events: list[TraceEvent] = []
        self.turns = self.attempts = self.rejected = 0
        self.sequence: list[str] = []
        self.usage: dict | None = None

    def emit(self, type_, **fields):
        self.events.append(TraceEvent(case_id=self.case_id, seq=len(self.events), type=type_,
                                      t_ms=self.clock.now_ms(), **fields))

    def add_usage(self, usage):
        if not usage:
            return
        self.usage = self.usage or {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
        for key in self.usage:
            self.usage[key] += int(usage.get(key) or 0)

    def finish(self, reason, resolution=None):
        status = status_for(reason)
        self.emit("terminal", status=status, reason=reason)
        return RunResult(case_id=self.case_id, mode=self.mode, status=status, reason=reason,
                         resolution=resolution, model_turns=self.turns, tool_attempts=self.attempts,
                         proposals_rejected=self.rejected, tool_sequence=self.sequence,
                         elapsed_ms=self.clock.now_ms() - self.start, usage=self.usage, events=self.events)

    def reject(self, turn, call, reason, stop="INVALID_PROPOSAL"):
        self.rejected += 1
        self.emit("proposal_rejected", turn=turn, call_id=call["id"], tool=str(call["name"]), reason=reason)
        return self.finish(stop)


def _execute(run, dispatcher, turn, call, limits):
    """Run one call, retrying a temporary failure once. Returns (ToolResult | None, stop_reason | None)."""
    retried = False
    while True:
        if run.attempts >= limits.max_tool_attempts:
            return None, "TOOL_LIMIT"
        run.attempts += 1
        run.sequence.append(call["name"])
        run.emit("tool_attempt", turn=turn, call_id=call["id"], tool=call["name"], attempt=run.attempts)
        result = dispatcher.run(call["name"], call["args"], call["id"])
        run.emit("tool_result", turn=turn, call_id=call["id"], tool=call["name"],
                 status="ok" if result.status == "ok" else result.error.code)
        if result.status == "ok" or result.error.code != "TEMPORARY_FAILURE":
            return result, None
        if retried:
            return result, "TOOL_FAILURE"
        retried = True


def _binding_ok(record: IntakeRecord, facts: Facts, call: dict) -> bool:
    """First call: use routing.check_route. Later: room must come from get_booking, topic from the intake."""
    if facts.booking is None and facts.rule is None and not facts.rule_missing:
        return check_route(record, call).action == "dispatch"
    if record.intent == "booking_policy" and facts.booking and facts.rule is None and not facts.rule_missing:
        args = call["args"]
        return (call["name"] == "get_room_rules" and args.get("room_id") == facts.booking["room_id"]
                and args.get("topic") == record.topic)
    return False


def _finish_answer(run, record, facts, text, turn):
    answer = parse_final_answer(text)
    resolution = validate_resolution(answer, record, facts) if answer is not None else None
    run.emit("final_answer", turn=turn, status="valid" if resolution else "invalid")
    if answer is None:
        return run.finish("INVALID_ANSWER")
    if resolution is None:
        return run.finish("UNSUPPORTED_ANSWER")
    return run.finish("ANSWERED", resolution)


def run_agent(case_id: str, intake, model, dispatcher, *, clock, limits: Limits | None = None,
              mode: str = "replay") -> RunResult:
    limits = limits or Limits()
    record = IntakeRecord.model_validate(intake) if isinstance(intake, dict) else intake
    run = _Run(case_id, clock, mode)
    run.emit("run_start")
    if record.missing_fields or record.intent == "other":
        return run.finish("CLARIFICATION_REQUIRED")

    llm = model.bind_tools(build_tools(dispatcher))
    messages = [SystemMessage(content=AGENT_SYSTEM_PROMPT), HumanMessage(content=record.model_dump_json())]
    facts, done = Facts(), set()

    while run.turns < limits.max_model_turns:
        turn = run.turns + 1
        try:
            reply = llm.invoke(messages)
        except Exception:  # noqa: BLE001
            return run.finish("PROVIDER_FAILURE")
        run.turns = turn
        usage = dict(reply.usage_metadata) if reply.usage_metadata else None
        run.add_usage(usage)
        run.emit("model_turn", turn=turn, usage=usage)

        if not reply.tool_calls:
            text = reply.content if isinstance(reply.content, str) else None
            return _finish_answer(run, record, facts, text, turn)

        first = reply.tool_calls[0]
        call = {"name": first["name"], "args": first["args"], "id": first.get("id") or f"call_{turn}"}
        run.emit("tool_proposal", turn=turn, call_id=call["id"], tool=str(call["name"]), args=call["args"])
        if len(reply.tool_calls) > 1:
            return run.reject(turn, call, "MULTIPLE_CALLS")
        if call["name"] not in TOOL_NAMES:
            return run.reject(turn, call, "UNKNOWN_TOOL")
        try:
            CONTRACTS[call["name"]][0].model_validate(call["args"])
        except ValidationError:
            return run.reject(turn, call, "INVALID_ARGUMENTS")
        key = (call["name"], json.dumps(call["args"], sort_keys=True))
        if key in done:
            return run.reject(turn, call, "REPEATED_CALL", stop="REPEATED_CALL")
        if not _binding_ok(record, facts, call):
            return run.reject(turn, call, "BINDING_VIOLATION")

        result, stop = _execute(run, dispatcher, turn, call, limits)
        if stop == "TOOL_LIMIT":
            return run.finish("TOOL_LIMIT")
        done.add(key)
        if result.status == "ok":
            if call["name"] == "get_booking":
                facts.booking = result.data
            else:
                facts.rule = result.data
        elif result.error.code == "NOT_FOUND" and call["name"] == "get_room_rules":
            facts.rule_missing = True
        elif result.error.code == "NOT_FOUND":
            return run.finish("RECORD_NOT_FOUND")
        else:
            return run.finish("TOOL_FAILURE")  # TEMPORARY_FAILURE after retry, INVALID_RESULT, ...
        messages += [reply, result.to_message()]

    return run.finish("TURN_LIMIT")
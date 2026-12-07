# Homework 3 Guide: "The agent that knows where to stop"

You edit only: `src/resolution.py`, `src/agent.py`, `tests/regression_fixture.json`, `report.md`, plus generated `evidence/`.
Everything else is provided: do not edit it.

## 0. Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m unittest -v test.sample_test   # fails until you finish steps 1-2
```

## 1. `src/resolution.py` (final answer: parse, validate, render)

Rules (from the provided code and statement):
- Model must reply with one JSON object: `kind`, `decision`, `evidence_ids`, `message`.
- Evidence must match **exactly** the records this run received and the decision depends on (order ignored; output order is canonical: booking id first, then rule id).
- Decision must equal `policy.decide(...)` for `booking_policy`.
- `message` shown to the user is built by code (`render_message`), never copied from the model.

### 1a. Imports (top of file, add)

```python
import json
from typing import Literal

from pydantic import ConfigDict, Field, ValidationError

from .policy import decide
```

### 1b. `FinalAnswer` + `parse_final_answer`

```python
class FinalAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["decision", "booking_status", "rule_info"]
    decision: Literal["allowed", "denied", "unknown"] | None
    evidence_ids: list[str]
    message: str = Field(min_length=1)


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
```

### 1c. `validate_resolution`

```python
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
        if reason != "BOOKING_CANCELLED" and rule is not None:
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
```

### 1d. `render_message`

```python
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
        return _REASONS[resolution.decision_reason]
    if resolution.kind == "booking_status":
        b = facts.booking
        state = "فعال" if b["status"] == "active" else "لغو شده"
        return f"رزرو {b['booking_id']} در وضعیت «{state}» است."
    return _describe(facts.rule["rule"])
```

## 2. `src/agent.py` (bounded loop)

Behavior map (derived from `data/conversations.jsonl`):

| Situation | Stop reason | Notes |
| :-- | :-- | :-- |
| `missing_fields` or intent `other` | `CLARIFICATION_REQUIRED` | 0 model turns |
| provider exception | `PROVIDER_FAILURE` | failed call is not counted as a turn |
| >1 tool call in a turn | `INVALID_PROPOSAL` | reject `MULTIPLE_CALLS` |
| unknown tool / bad args | `INVALID_PROPOSAL` | reject `UNKNOWN_TOOL` / `INVALID_ARGUMENTS` |
| same call again (args order ignored) | `REPEATED_CALL` | reject `REPEATED_CALL` |
| wrong tool order / guessed args | `INVALID_PROPOSAL` | reject `BINDING_VIOLATION` |
| `TEMPORARY_FAILURE` | retry once, no model turn | 2nd failure → `TOOL_FAILURE` |
| attempts would exceed 3 | `TOOL_LIMIT` | |
| `get_booking` NOT_FOUND | `RECORD_NOT_FOUND` | |
| `get_room_rules` NOT_FOUND | continue | `facts.rule_missing = True` |
| INVALID_RESULT | `TOOL_FAILURE` | |
| answer not valid JSON | `INVALID_ANSWER` | |
| answer disagrees with facts | `UNSUPPORTED_ANSWER` | |
| turns exhausted | `TURN_LIMIT` | |

Replace the whole file body with this (the `run_agent` signature stays the same):

```python
from __future__ import annotations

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
```

Note: only the retry-failure path reaches `TOOL_FAILURE` via the final `else` (the `stop == "TOOL_FAILURE"` value is covered by it).

## 3. Test and build evidence

```bash
python -m unittest -v test.sample_test      # Quera sample tests (step5 needs evidence/ first)
python -m unittest discover tests           # public tests
python -m src suite                         # writes evidence/outcomes.csv + traces.jsonl
python -m src case sc-01                    # inspect one trace
```
Compare each row of `evidence/outcomes.csv` with the `expected` block of the same case in `data/conversations.jsonl` (status, reason, tool_sequence, model_turns, tool_attempts, proposals_rejected, decision, evidence_ids).

## 4. Regression fixture (`tests/regression_fixture.json`)

Replace `[]` with a fixture for a real defect you hit while building (the fixture must fail on the buggy code and pass on the fixed one). Template (same format as `conversations.jsonl` + `fixes`):

```json
[
  {
    "case_id": "reg-01",
    "fixes": "The loop executed a repeated get_booking call when the arguments came in a different order.",
    "intake": {"intent": "booking_status", "booking_id": "B-104", "room_id": null, "topic": null, "missing_fields": []},
    "faults": {},
    "script": [
      {"tool_calls": [{"name": "get_booking", "args": {"booking_id": "B-104"}, "id": "c1"}], "content": "", "usage": {"input_tokens": 340, "output_tokens": 19, "total_tokens": 359}, "latency_ms": 400},
      {"tool_calls": [{"name": "get_booking", "args": {"booking_id": "B-104"}, "id": "c2"}], "content": "", "usage": {"input_tokens": 435, "output_tokens": 19, "total_tokens": 454}, "latency_ms": 400}
    ],
    "expected": {"status": "safe_failure", "reason": "REPEATED_CALL", "tool_sequence": ["get_booking"], "model_turns": 2, "tool_attempts": 1}
  }
]
```
Tips: `fixes` needs 5+ words. Make `fixes` truthful: reproduce the bug (e.g., temporarily remove `sort_keys=True`, or move the repeat check after the dispatch), see the test fail, restore, see it pass. Use that for report section 4.

## 5. Live runs

```bash
pip install -r requirements-live.txt
cp .env.example .env          # fill COURSE_API_BASE_URL, COURSE_API_KEY, COURSE_MODEL
python -m src live --case lv-01             # preview, sends nothing
python -m src live --case lv-01 --confirm   # real call (up to 4 attempts from the shared weekly allowance)
python -m src live --case lv-02 --confirm
python -m src suite                         # rebuild evidence: live rows now have mode=live
```
- A completed case is not resent; failures are saved as incomplete runs. Do NOT use `--again` unless you mean to spend allowance.
- After a timeout, check your usage before rerunning.
- Verify `evidence/live_runs.jsonl` exists and `outcomes.csv` shows `live` mode rows.

## 6. `report.md` (5 sections, keep headings)

Fill each TODO with short, evidence-backed text (case id, `seq` numbers from `evidence/traces.jsonl`, reasons from `outcomes.csv`):
1. **Success with a dependent call**: sc-01 (`get_booking` then `get_room_rules` using returned `R-17`; `denied`, `HOST_REQUIRED`, evidence `B-104`, `RR-17-GUEST`).
2. **Recoverable error**: sc-09 (`TEMPORARY_FAILURE` once, retry, 3 attempts, `ANSWERED`); say why the model never sees the internal error message.
3. **Safe stop**: e.g. sc-05 `RECORD_NOT_FOUND` (no rule call), sc-12 `REPEATED_CALL`, sc-14 `UNSUPPORTED_ANSWER`; explain what could go wrong without the stop.
4. **One bug and its fix**: the defect behind your regression fixture, how you found it, the test that guards it.
5. **Live run**: lv-01/lv-02 results, turns, tokens, latency; compare with the staff recording (lv-02 omits `RR-17-GUEST` from evidence: your validator treats that as unsupported).

## 7. Submit

```bash
python -m zipfile -c submission.zip src tests evidence report.md
python -m zipfile -l submission.zip       # check the content
```
Zip must contain only `src/`, `tests/`, `evidence/`, `report.md`. No `__pycache__`, no `.env`, no `submission.zip` inside itself (delete `__pycache__` folders first: `find . -name __pycache__ -prune -exec rm -rf {} +`).

## 8. Common pitfalls

- Counting a failed provider call as a model turn (expected `model_turns=1` in sc-20).
- Sending the internal backend error to the model (only the dispatcher's generic message is safe; you never need the exception text).
- Forgetting that a retry is not a new model turn and is not a repeat proposal.
- Comparing evidence ids with order (use sorted).
- Letting the model's `message` through: always use `render_message`.
- Hardcoding the room (it must come from `get_booking` result).

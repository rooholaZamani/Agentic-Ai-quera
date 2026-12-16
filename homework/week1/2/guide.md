# Homework 2 Guide: "Tools That Don't Guess"

Based on the Quera statement (`question.docx`) and the starter repo (`homework/2`).
Every snippet below was run on a copy of the starter project: sample tests pass, all 8 failure fixtures and all 24 argument fixtures give the expected code and lookup count.

Files you complete: `src/contracts.py`, `src/tools.py`, `src/dispatcher.py`, `src/routing.py`, `src/evaluate.py`, `tests/test_routing_regressions.py`, `report.md`.
Do NOT edit the other files.

Setup:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Build order (each step uses the previous one): contracts -> tools -> dispatcher -> routing -> evaluate. `tools.py` imports `dispatcher.py`, so do step 3 before running step 2's test.

> Part of the statement text was not readable (step 1 body, dispatcher rules 2-5, step 4 intro). I filled them from the starter code, the tests, the diagrams and the fixtures. Items marked **(verify)** are inferred.

---

## Step 1: `src/contracts.py`

Rules from the statement: result models are strict (`strict=True`, no value conversion). `rule` is a `Union` of three models with `Field(discriminator="kind")`. The checks that depend on two fields (kind vs topic) go in a `model_validator`.

Imports (replace `from pydantic import BaseModel`):

```python
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .schema import Topic
```

Replace the four stub classes and the two descriptions with:

```python
class _Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Result(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class GetBookingArgs(_Args):
    booking_id: str = Field(pattern=BOOKING_ID, description="Booking id: B- plus three digits, e.g. B-104.")


class GetRoomRulesArgs(_Args):
    room_id: str = Field(pattern=ROOM_ID, description="Room id: R- plus two digits, e.g. R-17. Never a booking id.")
    topic: Topic = Field(description="Which rule to read: guest_access, equipment or access_hours.")


class BookingResult(_Result):
    booking_id: str = Field(pattern=BOOKING_ID)
    room_id: str = Field(pattern=ROOM_ID)
    status: Literal["active", "cancelled"]
    host_listed: bool
    starts_at_local: str = Field(pattern=TEHRAN_TIME)


class GuestLimitRule(_Result):
    kind: Literal["guest_limit"]
    max_guests: int = Field(ge=0)
    requires_host: bool


class EquipmentListRule(_Result):
    kind: Literal["equipment_list"]
    items: list[str]


class LocalHoursRule(_Result):
    kind: Literal["local_hours"]
    opens_at: str = Field(pattern=HHMM)
    closes_at: str = Field(pattern=HHMM)

    @model_validator(mode="after")
    def _opens_before_closes(self):
        if self.opens_at >= self.closes_at:
            raise ValueError("opens_at must be earlier than closes_at")
        return self


class RuleResult(_Result):
    rule_id: str = Field(pattern=RULE_ID)
    room_id: str = Field(pattern=ROOM_ID)
    topic: Topic
    rule: Annotated[Union[GuestLimitRule, EquipmentListRule, LocalHoursRule], Field(discriminator="kind")]

    @model_validator(mode="after")
    def _kind_matches_topic(self):
        if self.rule.kind != KIND_FOR_TOPIC[self.topic]:
            raise ValueError("rule kind does not match topic")
        return self


GET_BOOKING_DESCRIPTION = (
    "Fetch one existing booking by its id (B- and three digits). Use it first for any question about a specific "
    "booking. Returns room_id, status, host_listed and starts_at_local. Do not call it when the booking id is "
    "missing or ambiguous, and never pass a room id."
)
GET_ROOM_RULES_DESCRIPTION = (
    "Fetch the rule of one room for one topic (guest_access, equipment or access_hours). Use the room the user named "
    "for general room questions and the room_id returned by get_booking for booking questions. Do not call it "
    "when the room is missing, and never guess a room from a booking id."
)
```

Replace `export_tool_schemas`:

```python
def export_tool_schemas() -> dict:
    return {"tools": [
        {"name": name, "description": description,
         "args_schema": args.model_json_schema(), "result_schema": result.model_json_schema()}
        for name, (args, result, description) in CONTRACTS.items()
    ]}
```

**(verify)** The statement says the contract = "argument schemas, result schemas, tool descriptions, schema export", but I could not read the exact JSON layout. This one mirrors `data/catalogs/*.json` (`{"tools": [...]}`).

Test: `python -m unittest -v test.sample_test` (step 1 test).

---

## Step 2: `src/tools.py`

`build_tools(dispatcher)` returns two `StructuredTool`s named `get_booking` and `get_room_rules`. Args schema = the contract model, description = the contract description, execution = `dispatcher.run`. With `response_format="content_and_artifact"` the function returns `(text, object)`: LangChain puts the text in `ToolMessage.content` and the object in `artifact`, and keeps the call id.

```python
from .contracts import CONTRACTS
from .dispatcher import ToolError, ToolResult


def build_tools(dispatcher) -> list[StructuredTool]:
    def make(name: str) -> StructuredTool:
        args_model, _, description = CONTRACTS[name]

        def call(**kwargs):
            result = dispatcher.run(name, kwargs)
            return result.content(), result

        def invalid(_exc) -> str:  # LangChain validates args before calling us: answer with the same safe text
            error = ToolError(code="INVALID_ARGUMENTS", message="The arguments do not match the tool contract.")
            return ToolResult(call_id="direct", tool=name, status="error", error=error).content()

        return StructuredTool.from_function(func=call, name=name, description=description,
                                            args_schema=args_model, response_format="content_and_artifact",
                                            handle_validation_error=invalid)

    return [make(name) for name in CONTRACTS]
```

The `invalid` handler is my addition (not in the statement): without it a bad argument raises a `ValidationError` out of LangChain instead of returning an error message.

---

## Step 3: `src/dispatcher.py`

Statement facts: `content()` returns compact JSON (no spaces, no newlines), at most 120 tokens by `tokens.py`. Success has only `status` and `data`. Error has only `status` and `error` with `code` and `message`. `to_message()` gives a `ToolMessage` with the same call id and tool name, `status` = `success`/`error`, `artifact` = the `ToolResult` itself. `run` checks in this order, and the first failing check decides:

1. unknown tool -> `UNKNOWN_TOOL` (0 lookups)
2. arguments -> `INVALID_ARGUMENTS` (0 lookups)
3. store read -> `TEMPORARY_FAILURE` or `NOT_FOUND` (1 lookup each)
4. result -> `INVALID_RESULT` (1 lookup)

The raw `TransientBackendError` text has host and port: never put it in the message. Messages are fixed and short.

Imports at the top:

```python
import json

from pydantic import BaseModel, ValidationError

from .contracts import CONTRACTS
from .stores import TransientBackendError
```

`ToolResult` methods:

```python
    def content(self) -> str:
        """The compact JSON text the model sees."""
        if self.status == "ok":
            body = {"status": "ok", "data": self.data}
        else:
            body = {"status": "error", "error": {"code": self.error.code, "message": self.error.message}}
        return json.dumps(body, ensure_ascii=False, separators=(",", ":"))

    def to_message(self) -> ToolMessage:
        return ToolMessage(content=self.content(), tool_call_id=self.call_id, name=self.tool,
                           status="success" if self.status == "ok" else "error", artifact=self)
```

`Dispatcher` methods:

```python
    def _fail(self, name, call_id, code, message, lookups=0) -> ToolResult:
        return ToolResult(call_id=call_id, tool=name, status="error",
                          error=ToolError(code=code, message=message), lookups=lookups)

    def run(self, name: str, args: dict, call_id: str = "direct") -> ToolResult:
        if name not in CONTRACTS:
            return self._fail(name, call_id, "UNKNOWN_TOOL", "Unknown tool.")
        args_model, result_model, _ = CONTRACTS[name]
        try:
            parsed = args_model.model_validate(args)
        except ValidationError:
            return self._fail(name, call_id, "INVALID_ARGUMENTS", "The arguments do not match the tool contract.")
        try:
            if name == "get_booking":
                record = self.booking_store.get(parsed.booking_id)
            else:
                record = self.rule_store.get(parsed.room_id, parsed.topic)
        except TransientBackendError:  # its text has internal host details: never forward it
            return self._fail(name, call_id, "TEMPORARY_FAILURE", "The data source is temporarily unavailable.", 1)
        if record is None:
            return self._fail(name, call_id, "NOT_FOUND", "No matching record.", 1)
        try:
            data = result_model.model_validate(record).model_dump(mode="json")
        except ValidationError:
            return self._fail(name, call_id, "INVALID_RESULT", "The stored record is invalid.", 1)
        return ToolResult(call_id=call_id, tool=name, status="ok", data=data, lookups=1)

    def dispatch(self, tool_call: dict) -> ToolMessage:
        """A LangChain tool call ({"name", "args", "id"}) in, a ToolMessage with the same id out."""
        return self.run(tool_call.get("name", ""), tool_call.get("args") or {}, tool_call.get("id", "direct")).to_message()
```

Notes: no retries (a failed lookup still counts as 1). On this data the longest success text is 100 estimated tokens, under the 120 limit.

Test: `python -m unittest -v test.sample_test` (steps 1-3) and `python -m unittest discover tests` (public acceptance examples).

---

## Step 4: `src/routing.py`

`check_route(record, proposal)` returns `RouteDecision(action, reason, call)`. Rules are checked in this exact order; the first one that holds decides. Booking questions = intent `booking_status` or `booking_policy`; room questions = intent `room_rules`.

| # | Condition | action | reason |
| :-: | :-- | :-- | :-- |
| 1 | `missing_fields` not empty | `clarify` | `MISSING_REFERENCE` |
| 2 | intent is `other` | `no_call` | `OTHER_INTENT` |
| 3 | no proposal | `no_call` | `NO_PROPOSAL` |
| 4 | proposed tool name unknown | `dispatch` | none |
| 5 | booking question, tool is not `get_booking` | `reject` | `BOOKING_FIRST` |
| 6 | booking question, `booking_id` differs from record | `reject` | `UNVERIFIED_ARGUMENT` |
| 7 | room question, tool is not `get_room_rules` | `reject` | `WRONG_TOOL` |
| 8 | room question, `room_id` or `topic` differs from record | `reject` | `UNVERIFIED_ARGUMENT` |
| 9 | everything else | `dispatch` | none |

In `dispatch`, `call` is the proposal itself. The unknown tool is passed to the dispatcher on purpose, so the dispatcher produces `UNKNOWN_TOOL`. Only the first model turn is checked.

Add the import `from .config import TOOL_NAMES` and replace the body:

```python
def check_route(record: IntakeRecord | dict, proposal: dict | None) -> RouteDecision:
    if isinstance(record, dict):
        record = IntakeRecord.model_validate(record)
    if record.missing_fields:
        return RouteDecision(action="clarify", reason="MISSING_REFERENCE")
    if record.intent == "other":
        return RouteDecision(action="no_call", reason="OTHER_INTENT")
    if proposal is None:
        return RouteDecision(action="no_call", reason="NO_PROPOSAL")
    name, args = proposal["name"], proposal.get("args") or {}
    if name not in TOOL_NAMES:  # on purpose: the dispatcher answers UNKNOWN_TOOL itself
        return RouteDecision(action="dispatch", call=proposal)
    if record.intent in ("booking_status", "booking_policy"):
        if name != "get_booking":
            return RouteDecision(action="reject", reason="BOOKING_FIRST")
        if args.get("booking_id") != record.booking_id:
            return RouteDecision(action="reject", reason="UNVERIFIED_ARGUMENT")
    else:  # room_rules
        if name != "get_room_rules":
            return RouteDecision(action="reject", reason="WRONG_TOOL")
        if args.get("room_id") != record.room_id or args.get("topic") != record.topic:
            return RouteDecision(action="reject", reason="UNVERIFIED_ARGUMENT")
    return RouteDecision(action="dispatch", call=proposal)
```

Why `args.get(...)` and not whole-dict equality: for a booking question only `booking_id` is compared (a `booking_policy` proposal to `get_booking` has no topic).

---

## Step 5: `src/evaluate.py`

Matrix columns (11): `case_id, catalog_variant, mode, expected_action, proposed_tool, args_valid, route_action, status, store_lookups, tool_correct, no_call_correct`.

- `expected_action`: `no_call` or `call:<tool>`.
- `args_valid`: contract check of the proposal args. `None` when there is no proposal or the tool is unknown.
- `route_action`: the router's `action`.
- `status`: for `dispatch` -> `ok` or the error code; for `reject` -> `REJECTED:<reason>`; otherwise `CLARIFY` or `NO_CALL`.
- `store_lookups`: lookups of both stores together.
- `tool_correct`: only when a call is expected (else `None`). `no_call_correct`: only when no call is expected (else `None`).
- `evaluate_failure`: runs one fault fixture with `FaultPlan`; `catalog_variant="fault_fixture"`, `mode="replay"`, `route_action="dispatch"`.
- `score_catalog`: counts only replay rows of one catalogue; averages skip `None`, round to 4 digits, `None` when nothing to average.

Imports and full file body (replace the stubs):

```python
from pydantic import ValidationError

from .contracts import CONTRACTS
from .dispatcher import Dispatcher
from .replay import first_proposal
from .routing import check_route
from .stores import FaultPlan, load_stores


def expected_action(expected: dict) -> str:
    return "no_call" if expected["action"] == "no_call" else f"call:{expected['tool']}"


def args_valid(proposal: dict | None) -> bool | None:
    if proposal is None or proposal["name"] not in CONTRACTS:
        return None
    try:
        CONTRACTS[proposal["name"]][0].model_validate(proposal["args"])
    except ValidationError:
        return False
    return True


def _status(decision, result) -> str:
    if decision.action == "dispatch":
        return "ok" if result.status == "ok" else result.error.code
    if decision.action == "reject":
        return f"REJECTED:{decision.reason}"
    return "CLARIFY" if decision.action == "clarify" else "NO_CALL"


def evaluate_proposal(case: dict, variant: str, mode: str, message, stores=None) -> dict:
    proposal = first_proposal(message)
    decision = check_route(case["intake"], proposal)
    result, lookups = None, 0
    if decision.action == "dispatch":
        bookings, rules = stores or load_stores()
        result = Dispatcher(bookings, rules).run(proposal["name"], proposal["args"], proposal["id"])
        lookups = bookings.lookups + rules.lookups
    expected = case["expected"]
    calls_expected = expected["action"] == "call"
    return {
        "case_id": case["case_id"], "catalog_variant": variant, "mode": mode,
        "expected_action": expected_action(expected),
        "proposed_tool": proposal["name"] if proposal else None,
        "args_valid": args_valid(proposal),
        "route_action": decision.action,
        "status": _status(decision, result),
        "store_lookups": lookups,
        "tool_correct": (proposal is not None and proposal["name"] == expected["tool"]) if calls_expected else None,
        "no_call_correct": (proposal is None) if not calls_expected else None,
    }


def evaluate_failure(fixture: dict) -> dict:
    faults = fixture.get("faults") or {}
    bookings, rules = load_stores(FaultPlan(temporary=dict(faults.get("temporary", {})),
                                            malformed=dict(faults.get("malformed", {}))))
    call = fixture["call"]
    result = Dispatcher(bookings, rules).run(call["name"], call["args"], call["id"])
    return {
        "case_id": fixture["failure_id"], "catalog_variant": "fault_fixture", "mode": "replay",
        "expected_action": f"call:{call['name']}", "proposed_tool": call["name"],
        "args_valid": args_valid(call), "route_action": "dispatch",
        "status": "ok" if result.status == "ok" else result.error.code,
        "store_lookups": bookings.lookups + rules.lookups,
        "tool_correct": None, "no_call_correct": None,
    }


def _mean(values: list) -> float | None:
    return round(sum(values) / len(values), 4) if values else None


def score_catalog(rows: list[dict], variant: str) -> dict:
    mine = [r for r in rows if r["catalog_variant"] == variant and r["mode"] == "replay"]
    return {
        "cases": len(mine),
        "tool_choice_accuracy": _mean([r["tool_correct"] for r in mine if r["tool_correct"] is not None]),
        "argument_validity": _mean([r["args_valid"] for r in mine if r["args_valid"] is not None]),
        "no_call_accuracy": _mean([r["no_call_correct"] for r in mine if r["no_call_correct"] is not None]),
        "lookups_on_no_call_cases": sum(r["store_lookups"] for r in mine if r["no_call_correct"] is not None),
    }
```

Note: `evaluate_failure` must NOT call `check_route` (no intake for faults), it only runs the dispatcher.

---

## Step 6: `tests/test_routing_regressions.py`

Statement: at least two methods named `test_regression_*`; each rebuilds one failing case (intake record + the model's proposal) and checks the code now handles it with no store lookup. Real failures from `data/recordings/ambiguous.jsonl`:

```python
import unittest

from src.routing import check_route
from src.stores import load_stores


def route(record, proposal):
    bookings, rules = load_stores()
    decision = check_route(record, proposal)
    return decision, bookings.lookups + rules.lookups


class RoutingRegressions(unittest.TestCase):
    def test_regression_first_failure(self):
        # rt-10: booking question, the model guessed a room tool and used the booking id as room id
        record = {"intent": "booking_policy", "booking_id": "B-140", "room_id": None, "topic": "guest_access",
                  "missing_fields": []}
        proposal = {"name": "get_room_rules", "args": {"room_id": "B-140", "topic": "guest"}, "id": "call_f52ee8a60f1a"}
        decision, lookups = route(record, proposal)
        self.assertEqual((decision.action, decision.reason, lookups), ("reject", "BOOKING_FIRST", 0))

    def test_regression_second_failure(self):
        # rt-14: the model changed B-402 into B402
        record = {"intent": "booking_status", "booking_id": "B-402", "room_id": None, "topic": None,
                  "missing_fields": []}
        proposal = {"name": "get_booking", "args": {"booking_id": "B402"}, "id": "call_7544e8e1487e"}
        decision, lookups = route(record, proposal)
        self.assertEqual((decision.action, decision.reason, lookups), ("reject", "UNVERIFIED_ARGUMENT", 0))
```

Keep the `if __name__ == "__main__": unittest.main()` at the bottom. Other usable failures: `rt-01` (topic `guests` -> UNVERIFIED_ARGUMENT), `rt-03` (`get_booking` for a room question -> WRONG_TOOL).

---

## Step 7: Evidence

```bash
python -m src evidence
python -m unittest -v test.sample_test
python -m unittest discover tests
```

Expected: `wrote 62 rows` (48 replay + 8 error + 6 live-or-staff), and the summary table. My run gave:

| catalogue | cases | tool choice | valid args | no-call accuracy | no-call lookups |
| :-: | :-: | :-: | :-: | :-: | :-: |
| ambiguous | 24 | 0.6667 | 0.6667 | 0.3333 | 0 |
| precise | 24 | 0.9444 | 1.0 | 0.8333 | 0 |

If your numbers differ, the judge will re-run your code on the same rows, so check steps 4-5 first.

---

## Step 8: Live comparison (optional, shared quota)

The statement says about 6 attempts for this homework (3 cases x 2 catalogues), and the weekly quota is shared by three exercises. Always preview first.

```bash
cp .env.example .env            # fill the 3 values from the course team
pip install -r requirements-live.txt
python -m src live              # preview only, sends nothing
python -m src live --confirm    # sends only missing pairs, stops at the first error
python -m src evidence          # rebuild the CSV with the live rows
```

- Rerun the same command after an error: saved cases are not sent again. A timed-out request may already have been billed.
- Changing a tool description changes the request digest, so those `student` cases are sent again. Finish steps 1-6 first.
- Without a live log the CSV uses the staff recordings for the live rows (mode `staff_recording`), so a live run is optional for the files, but the report needs a live comparison section: say clearly which rows are live and which are staff recordings.
- `.env` is never part of the submission.

---

## Step 9: `report.md`

Four sections, at least 30 words each, no `TODO` left. Fill `report.md` with real content:

1. **Two contract changes**: two changes of our contract compared with the ambiguous catalogue, and the effect of each. Ideas from the data: `pattern` on ids (stops `B402`, `b-104`, `R-17` vs `B-104`); `topic` enum (stops `guests`, `guest`); `extra="forbid"`; description "never pass a room id" (stops booking id used as room id).
2. **Catalogue comparison on replay**: compare `ambiguous` and `precise` with the numbers of the summary table.
3. **Live comparison**: say explicitly the mode of each live row (`live`, `staff_recording` or `skipped`) and explain the results.
4. **One error and its layer**: pick one, say which layer fixes it. Examples: `B-999` -> `NOT_FOUND` (database layer, 1 lookup); `room_id="B-104"` -> `INVALID_ARGUMENTS` (argument layer, 0 lookups); room tool for a booking question -> `BOOKING_FIRST` (routing guard). "Each layer catches only one kind of error and returns a short safe message."

---

## Step 10: Submit

```bash
python -m zipfile -c submission.zip src tests evidence report.md
python -m zipfile -l submission.zip
```

The zip must contain `src/`, `tests/`, `evidence/`, `report.md` at its root. The statement says the list must not show `__pycache__`; my zip did contain them, so delete them first:

```bash
find . -name __pycache__ -type d -prune -exec rm -rf {} +
```

(On Windows PowerShell: `Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force`.) The judge keeps only these files, so `.env` and extras are unnecessary.

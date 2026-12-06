# Homework 1: Full Implementation Guide

Everything you must write is below, in the order you should do it.
Do **not** edit: `runner.py`, `provider.py`, `config.py`, `tokens.py`, `__main__.py`, `baseline.txt`, `schema_guided.txt`, recordings, data files.

Files you edit: `references.py`, `schema.py`, `intake.py`, `client.py`, `metrics.py`, `recommend.py`, `prompts/student_revision.txt`, `tests/regression_cases.json`, `report.md`.

Test after each step:
```bash
python -m unittest -v test.sample_test
python -m unittest discover tests
```
(Some tests will keep failing until later steps are done. That is normal.)

Items marked **[check]** are my best reading of the statement PDF (its text was garbled). Compare them with the PDF.

---

## Step 1: `src/references.py`

Replace the whole file with:

```python
"""Booking and room references: digit normalization and deterministic extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Persian (U+06F0..) and Arabic-Indic (U+0660..) digits -> ASCII
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

# Not preceded by an ASCII letter/digit (rejects "XB-605"), not followed by a digit (rejects "B-1045").
_BOOKING = re.compile(r"(?<![A-Za-z0-9])B-([0-9]{3})(?![0-9])", re.IGNORECASE)
_ROOM = re.compile(r"(?<![A-Za-z0-9])R-([0-9]{2})(?![0-9])", re.IGNORECASE)
_BOOKING_FULL = re.compile(r"B-[0-9]{3}")
_ROOM_FULL = re.compile(r"R-[0-9]{2}")


@dataclass
class References:
    booking_ids: list[str] = field(default_factory=list)
    room_ids: list[str] = field(default_factory=list)


def normalize_digits(text: str) -> str:
    """Persian and Arabic-Indic digits become ASCII digits. Nothing else changes."""
    return text.translate(_DIGITS)


def canonical_reference(value: object) -> str | None:
    """Canonical form of a reference proposed by the model (see the statement)."""
    if not isinstance(value, str):
        return None
    text = normalize_digits(value).strip().upper()
    if _BOOKING_FULL.fullmatch(text) or _ROOM_FULL.fullmatch(text):
        return text
    return None


def is_booking_id(value: str | None) -> bool:
    canon = canonical_reference(value)
    return canon is not None and canon.startswith("B-")


def is_room_id(value: str | None) -> bool:
    canon = canonical_reference(value)
    return canon is not None and canon.startswith("R-")


def extract_references(message: str) -> References:
    """Distinct canonical references written in the message, in order of first appearance."""
    text = normalize_digits(message or "")
    bookings = list(dict.fromkeys(f"B-{m.group(1)}" for m in _BOOKING.finditer(text)))
    rooms = list(dict.fromkeys(f"R-{m.group(1)}" for m in _ROOM.finditer(text)))
    return References(bookings, rooms)
```

Quick self-check in a Python shell:
`extract_references("B-140 یا B-۱۰۴؟ همون B-140").booking_ids == ["B-140", "B-104"]`, and `extract_references("XB-605 B-1045 B-10")` gives empty lists.

---

## Step 2: `src/schema.py`

Change the import line and fill the two classes. Everything else in the file stays.

```python
from pydantic import BaseModel, ConfigDict, Field
```

```python
class ModelIntake(BaseModel):
    """Exactly what the model must return."""

    model_config = ConfigDict(extra="forbid", strict=True)

    intent: Intent
    booking_id: str | None
    room_id: str | None
    topic: Topic | None


class IntakeRecord(BaseModel):
    """What the rest of the application trusts. Built by application code, never by the model."""

    model_config = ConfigDict(extra="forbid")

    intent: Intent
    booking_id: str | None = None
    room_id: str | None = None
    topic: Topic | None = None
    missing_fields: list[FieldName] = Field(default_factory=list)
```

Why: all four `ModelIntake` fields have no default, so a missing key is `schema_invalid`. `extra="forbid"` rejects `confidence`. `strict=True` rejects `booking_id: 104` (an int).

---

## Step 3: `src/client.py`

Update the imports:

```python
from .config import COHORT_MODEL, INPUT_USD_PER_MILLION, MAX_OUTPUT_TOKENS, OUTPUT_USD_PER_MILLION
from .provider import CASE_HEADER, PROMPT_HEADER, Clock, MonotonicClock, ProviderError, Transport
```

Replace the `estimated_cost_usd` property body:

```python
    @property
    def estimated_cost_usd(self) -> float | None:
        if self.input_tokens is None or self.output_tokens is None:
            return None
        return (self.input_tokens * INPUT_USD_PER_MILLION
                + self.output_tokens * OUTPUT_USD_PER_MILLION) / 1_000_000
```

Replace the two methods of `DirectClient`:

```python
    def build_request(self, messages: list[dict], max_output_tokens: int | None = None) -> dict:
        limit = self.max_output_tokens if max_output_tokens is None else max_output_tokens
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_OUTPUT_TOKENS:
            raise ValueError(f"max_output_tokens must be an integer between 1 and {MAX_OUTPUT_TOKENS}")
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list")
        for m in messages:
            if (not isinstance(m, dict) or m.get("role") not in ("system", "user", "assistant")
                    or not isinstance(m.get("content"), str)):
                raise ValueError("every message needs a valid role and string content")
        return {
            "model": self.model,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
            "max_completion_tokens": limit,
        }

    def complete(self, messages: list[dict], *, case_id: str, prompt_version: str,
                 max_output_tokens: int | None = None) -> ModelCall:
        payload = self.build_request(messages, max_output_tokens)
        headers = {CASE_HEADER: case_id, PROMPT_HEADER: prompt_version}

        start = self.clock.now_ms()
        response = self.transport.post_json(CHAT_PATH, payload, headers)
        elapsed = self.clock.now_ms() - start

        body = response.body if isinstance(response.body, dict) else {}
        if response.status != 200:
            error = body.get("error")
            detail = error.get("message") if isinstance(error, dict) else None
            raise ProviderError("http_error", f"HTTP {response.status}: {detail or 'request failed'}",
                                status=response.status)

        try:
            choice = body["choices"][0]
            text = choice["message"].get("content")
            finish_reason = choice.get("finish_reason")
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise ProviderError("bad_response", "response has no choices[0].message", status=response.status) from exc
        if text is not None and not isinstance(text, str):
            raise ProviderError("bad_response", "message content is not a string", status=response.status)

        usage = body.get("usage") if isinstance(body.get("usage"), dict) else {}
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        mode = getattr(self.transport, "mode", "replay")

        return ModelCall(
            text=text,
            request_id=body.get("id"),
            model=self.model,
            case_id=case_id,
            prompt_version=prompt_version,
            mode=mode,
            max_output_tokens=payload["max_completion_tokens"],
            input_tokens=input_tokens if isinstance(input_tokens, int) else None,
            output_tokens=output_tokens if isinstance(output_tokens, int) else None,
            latency_ms=elapsed if mode == "live" else None,   # [check] latency only in live mode
            finish_reason=finish_reason,
        )
```

Sample test 1 (`test_step1_...`) should pass now.

---

## Step 4: `src/intake.py`

Replace the whole file with the code below. (`build_prompt` and `run_intake` are included here too.)

```python
"""From one user message to a typed intake outcome."""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from .config import MAX_INPUT_TOKENS
from .references import canonical_reference, extract_references, is_booking_id, is_room_id
from .schema import (FIELD_ORDER, REQUIRED_FIELDS, ContextLimitExceeded, IntakeAccepted, IntakeOutcome,
                     IntakeRecord, IntakeRejected, ModelIntake, PromptBuild)
from .tokens import message_tokens

_FENCE = re.compile(r"^```[A-Za-z]*\s*(.*?)\s*```$", re.DOTALL)


def _reject(reason: str, detail: str = "") -> IntakeRejected:
    return IntakeRejected(reason=reason, detail=detail)


def parse_model_output(text: str | None) -> ModelIntake | IntakeRejected:
    """Raw model text -> ModelIntake, or a typed rejection. Never raises."""
    if not isinstance(text, str) or not text.strip():
        return _reject("invalid_json", "empty output")
    body = text.strip()
    fenced = _FENCE.match(body)
    if fenced:
        body = fenced.group(1)
    try:
        data = json.loads(body)
    except (ValueError, RecursionError) as exc:
        return _reject("invalid_json", str(exc)[:200])
    if not isinstance(data, dict):
        return _reject("schema_invalid", "top-level JSON value must be an object")
    try:
        parsed = ModelIntake.model_validate(data)
    except ValidationError as exc:
        errors = exc.errors()
        only_bad_intent = all(e["loc"] == ("intent",) and e["type"] == "literal_error" for e in errors)
        if only_bad_intent and isinstance(data.get("intent"), str):
            return _reject("unsupported_intent", f"unknown intent {data['intent']!r}")
        return _reject("schema_invalid", f"{exc.error_count()} validation error(s)")
    if is_room_id(parsed.booking_id) or is_booking_id(parsed.room_id):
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
    values = {"booking_id": booking_id, "room_id": room_id, "topic": parsed.topic}
    missing = [f for f in FIELD_ORDER if f in required and values[f] is None]
    return IntakeRecord(intent=parsed.intent, booking_id=booking_id, room_id=room_id,
                        topic=parsed.topic, missing_fields=missing)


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
```

Notes:
- `test_malformed.py` (12 cases) and `test_public.py` should pass now. If `mal-05` gives `schema_invalid`, your `ModelIntake.intent` is not `Intent`-typed or the check on `literal_error` is off.
- If `ctx-heavy` fails the `<= 2400` assertion, print `message_tokens(messages)` and check the loop.

---

## Step 5: `src/metrics.py`

Replace the file with:

```python
"""Scoring functions for the replay evaluator."""

from __future__ import annotations

from dataclasses import dataclass

from .schema import IntakeAccepted


@dataclass
class RowScore:
    case_id: str
    schema_valid: bool
    intent_match: bool | None
    id_match: bool | None
    clarification: str | None


def score_row(case_id: str, outcome, expected: dict | None) -> RowScore:
    """Compare one outcome with its label. Without a label only schema validity is known."""
    valid = isinstance(outcome, IntakeAccepted)
    if expected is None:
        return RowScore(case_id, valid, None, None, None)
    record = outcome.record if valid else None
    intent_match = bool(record and record.intent == expected["intent"])
    id_match = bool(record and record.booking_id == expected.get("booking_id")
                    and record.room_id == expected.get("room_id"))
    predicted = bool(record and record.missing_fields)   # [check] rejected outcome = no clarification predicted
    actual = bool(expected.get("missing_fields"))
    if predicted:
        clarification = "tp" if actual else "fp"
    else:
        clarification = "fn" if actual else "tn"
    return RowScore(case_id, valid, intent_match, id_match, clarification)


def _ratio(num: int, den: int) -> float | None:
    return num / den if den else None


def summarize(scores: list[RowScore]) -> dict:
    n = len(scores)
    labelled = [s for s in scores if s.intent_match is not None]
    count = {k: sum(1 for s in labelled if s.clarification == k) for k in ("tp", "fp", "fn", "tn")}
    return {
        "n": n,
        "labelled": len(labelled),
        "schema_validity": _ratio(sum(s.schema_valid for s in scores), n),
        "intent_accuracy": _ratio(sum(bool(s.intent_match) for s in labelled), len(labelled)),
        "id_accuracy": _ratio(sum(bool(s.id_match) for s in labelled), len(labelled)),
        "clarification_precision": _ratio(count["tp"], count["tp"] + count["fp"]),
        "clarification_recall": _ratio(count["tp"], count["tp"] + count["fn"]),
        **{k: v for k, v in count.items()},
    }


def breakdown(scores: list[RowScore], cases: dict[str, dict], by: str) -> dict[str, dict]:
    """summarize() per value of a case attribute such as language, id_ambiguity or length."""
    groups: dict[str, list[RowScore]] = {}
    for score in scores:
        groups.setdefault(cases[score.case_id][by], []).append(score)
    return {key: summarize(groups[key]) for key in sorted(groups)}
```

`test_step4_...` should pass (schema_validity 1.0, intent_accuracy 1.0).

---

## Step 6: `src/recommend.py`

Replace the file with:

```python
"""Pick a model from the frozen profiles under the course constraints."""

from __future__ import annotations

_EPS = 1e-12


def worst_case_cost(profile: dict, constraints: dict) -> float:
    """Cost of one attempt that uses the full input budget and the full output limit."""
    return (constraints["max_input_tokens"] * profile["input_usd_per_million"]
            + constraints["max_output_tokens"] * profile["output_usd_per_million"]) / 1_000_000


def recommend_model(profiles: list[dict], constraints: dict) -> dict:
    eligible, rejected = [], {}
    for p in profiles:
        cost = worst_case_cost(p, constraints)
        reasons = []
        if cost > constraints["max_cost_per_attempt_usd"] + _EPS:
            reasons.append("cost")
        if p["schema_validity"] < constraints["min_schema_validity"]:
            reasons.append("schema_validity")
        if p["p95_latency_ms"] > constraints["max_p95_latency_ms"]:
            reasons.append("latency")
        if reasons:
            rejected[p["profile_id"]] = reasons
        else:
            eligible.append((p, cost))
    # [check] tie-break: highest intent accuracy, then lowest cost
    eligible.sort(key=lambda pc: (-pc[0]["intent_accuracy"], pc[1]))
    best = eligible[0][0]["profile_id"] if eligible else None
    return {"profile_id": best, "eligible": [p["profile_id"] for p, _ in eligible], "rejected": rejected}
```

Expected: nano costs exactly `0.00112` (allowed), large is rejected for `cost` and `latency`. `test_step5_...` expects `"nano"`.

---

## Step 7: First full run

```bash
python -m src evaluate
```
It prints the markdown tables and writes `evidence/results.csv`. Check:
- the CSV has at least 96 `replay` rows;
- no exceptions. A `replay_mismatch` (HTTP 409) means your code changed the system prompt or the user message before sending: pass them through unchanged.

Sanity checks on `schema_guided` (from the recordings):
- `dev-19` (code fence) is accepted, `ho-21` (extra text after the JSON) is `rejected:invalid_json`.
- `dev-02`, `dev-08`, `ho-11` give `booking_id = None` and `missing_fields = booking_id` because two bookings appear.
- `ho-19` (`B-1045`) and `dev-21` (`B-10`) give `booking_id = None`.
- `baseline` `dev-01` is `rejected:unsupported_intent`, `dev-04` is `rejected:invalid_json`.

---

## Step 8: Improve the prompt (`prompts/student_revision.txt`)

Errors that remain after your code fixes IDs (from `schema_guided` recordings): wrong intent (`booking_status` instead of `booking_policy` in `dev-10`, `dev-20`, `ho-01`, `ho-15`, `ho-18`), invented topic (`ho-13` access_hours, `ho-24` guest_access), extra trailing text (`ho-21`).

Replace the file content with this (it keeps the original structure and adds targeted rules):

```text
You turn one message sent to the campus booking desk into a JSON object.
Return only the JSON object. Do not write anything before or after it: no explanation, no code fence.

The object has exactly these four keys. Use null when a value is not stated.
- intent: one of "booking_status", "room_rules", "booking_policy", "other".
  - booking_status: the user only asks about the state of an existing booking (active, cancelled, confirmed, went through).
  - room_rules: the user asks about a room's general rule, with no booking involved. A message that only mentions a room reference is room_rules.
  - booking_policy: the user asks whether something is allowed or available for a booking (guests, equipment, opening hours at the booking time), even if no booking reference is written. If a booking appears together with a rule question, the intent is booking_policy, never booking_status.
  - other: anything else (thanks, food, dorm, student card, general chat).
- booking_id: a booking reference written as B- and exactly three digits (B-104), or null. Use null for any other shape such as B-10 or B-1045.
- room_id: a room reference written as R- and exactly two digits (R-17), or null.
- topic: one of "guest_access", "equipment", "access_hours", or null.
  - guest_access: bringing visitors or guests.
  - equipment: projectors, whiteboards, microphones and other items in the room.
  - access_hours: when the room is open.
  - Use a topic only if the message clearly asks about it. If the user asks about "rules" or "the room" without saying what, topic is null. Do not guess.

Copy references exactly as they appear in the message, including the digits. Never invent a reference.
Put a booking reference only in booking_id and a room reference only in room_id.
If the user lists several different bookings (or rooms) and does not say which one, use null for that field.
```

Then edit **one thing at a time** and justify each change in the report. Replay mode has recordings only for `baseline` and `schema_guided`, so `student_revision` can only be measured in live mode (Step 10).

---

## Step 9: Regression cases (`tests/regression_cases.json`)

Messages must be new (not in dev/heldout/live), `expected` must obey the application rules, and `fixes` needs at least 5 words. Use this content (or your own variants):

```json
[
  {
    "case_id": "reg-01",
    "message": "رزرو B-٠٩٩ هنوز فعاله؟",
    "expected": {"intent": "booking_status", "booking_id": "B-099", "room_id": null, "topic": null, "missing_fields": []},
    "error_category": "digit normalization (Arabic-Indic digits with leading zero)",
    "fixes": "Keeps B-099 as the canonical id after Arabic-Indic digits are normalized."
  },
  {
    "case_id": "reg-02",
    "message": "Is a microphone allowed in room R-52?",
    "expected": {"intent": "room_rules", "booking_id": null, "room_id": "R-52", "topic": "equipment", "missing_fields": []},
    "error_category": "intent confusion (room rule vs booking policy)",
    "fixes": "Keeps room rules for a room reference without any booking mentioned."
  },
  {
    "case_id": "reg-03",
    "message": "I booked B-4021, can you tell me its status?",
    "expected": {"intent": "booking_status", "booking_id": null, "room_id": null, "topic": null, "missing_fields": ["booking_id"]},
    "error_category": "malformed reference (four digits)",
    "fixes": "A four-digit booking reference is never accepted, so the id is requested."
  },
  {
    "case_id": "reg-04",
    "message": "B-120 and B-121 are both mine, is a guest allowed?",
    "expected": {"intent": "booking_policy", "booking_id": null, "room_id": null, "topic": "guest_access", "missing_fields": ["booking_id"]},
    "error_category": "multiple booking references",
    "fixes": "Two different bookings leave the id unresolved and ask the user to clarify."
  }
]
```

Run `python -m unittest discover tests` (all of `test_regressions.py` must pass).

---

## Step 10: Live check (optional but part of the report)

1. Copy `.env.example` to `.env` and fill `COURSE_API_BASE_URL`, `COURSE_API_KEY`, `COURSE_MODEL` (the course team announces them). Never put `.env` in the zip.
2. Preview (sends nothing): `python -m src live --prompt student_revision`
3. Send: `python -m src live --prompt student_revision --confirm`
4. If it stops on an error, rerun the same command (saved cases are not resent). A timed-out request may have been billed once: check usage first.
5. Also run `python -m src live --prompt schema_guided --confirm` if you want live results for the frozen prompt (otherwise staff recordings are used).
6. Run `python -m src evaluate` again so `results.csv` contains your live rows.

No API key? That is fine: rows stay `staff_recording` / `skipped`. Say so in the report.

---

## Step 11: `report.md`

Fill every `TODO` section (use Persian if the course asks for it):

| Section | What to write |
| :-- | :-- |
| Recommended model | Run `python -m src recommend`. Give worst-case cost of nano (0.00112 USD, equals the limit) and of large (0.002253+0.00264 USD range: over the limit), p95 latency (1900 ms vs 3400 ms, limit 2500), and the final choice: `nano`. |
| Prompt comparison on replay | Paste the table printed by `python -m src evaluate` (baseline vs schema_guided). Say which metric improved and why (JSON-only output, enum names). |
| Error table | Use the "dev errors" table from the output. For each error: category (wrong intent, invented topic, extra text, unsupported value) and whether code or prompt fixes it. |
| Targeted change and regression cases | Describe your one prompt change, the error it targets, and list `reg-01..reg-04` with what each one keeps stable. |
| Live check | Report the live rows for `schema_guided` vs `student_revision`: schema validity, intent, ids, tokens, latency, cost. State honestly if no key was available. |
| Final recommendation | One paragraph: model, prompt version, the code safeguards (ID verification, typed rejection, context limit), and remaining risks. |

---

## Step 12: Submission

```bash
python -m src evaluate
python -m zipfile -c submission.zip src prompts tests evidence report.md
python -m zipfile -l submission.zip
```
Before zipping, delete every `__pycache__` folder and make sure `.env` is not included.

## Final checklist
- [ ] `python -m unittest -v test.sample_test` all pass
- [ ] `python -m unittest discover tests` all pass
- [ ] `evidence/results.csv` regenerated after your last change
- [ ] `student_revision.txt` changed, 4 regression cases added
- [ ] `report.md` has no `TODO`
- [ ] zip has `src/ prompts/ tests/ evidence/ report.md` only

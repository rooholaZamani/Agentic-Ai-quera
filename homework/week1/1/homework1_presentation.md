---
marp: true
theme: default
paginate: true
transition: fade
style: |
  section { font-size: 28px; }
  section h1 { color: #1f4e9c; }
  section h2 { color: #1f4e9c; }
  code { font-size: 0.85em; }
  pre { font-size: 0.7em; }
  table { font-size: 0.75em; }
  section.lead { text-align: center; }
  .ok { color: #1a7f37; font-weight: bold; }
  .bad { color: #c62828; font-weight: bold; }
---

<!-- _class: lead -->

# From a Messy Message to a Tidy Form

### Week 1 homework: LLM-based intake for a campus booking desk

Python · Pydantic · typed outcomes · evaluation

<!--
یادداشت ارائه: این پروژه یعنی تبدیل یک پیام نامرتب دانشجو به یک فرم JSON مرتب، و مهم‌تر از آن، اینکه به خروجی مدل اعتماد نکنیم و همه چیز را در کد بررسی کنیم.
-->

---

## What problem are we solving?

A student writes a free-form message. The desk needs a **structured record**.

```text
Message:  "میشه برای رزرو B-۱۰۴ مهمون بیارم؟"

Record:   intent        = booking_policy
          booking_id    = B-104
          room_id       = null
          topic         = guest_access
          missing_fields = []
```

* The model reads the message and proposes JSON
* **Our code decides what is trusted**
* Missing information is reported, not guessed

<!--
مدل فقط پیشنهاد می‌دهد؛ کد ما تصمیم می‌گیرد چه چیزی قابل قبول است.
-->

---

## Why not just trust the model?

Real mistakes found in the recordings:

| Model output | Problem |
| :-- | :-- |
| `"B-001"` for "my booking" | invented ID |
| `"B-۱۰۴"` (Persian digits) | not canonical |
| picks `B-104` from "B-104 or B-140" | silently guesses |
| `"R-17, R-22"` in `room_id` | two values in one field |
| JSON inside a code fence, or text after it | not pure JSON |
| intent `guest_request`, topic `projector` | values outside the allowed list |

**Lesson: validate everything in code.**

---

## What the assignment asks (the big picture)

1) Build a **client** that sends one request and returns a typed call record
2) Extract and normalize **references** (B-123, R-17), including Persian digits
3) Define the **schemas** (what the model returns vs. what the app trusts)
4) Build the **intake** pipeline: prompt, parse, validate, typed outcomes
5) Compute **metrics** and compare prompts
6) Choose a **model** under cost / quality / latency limits
7) Improve the prompt, add **regression cases**, run a **live check**, write the **report**

<!--
هفت کار اصلی؛ هر کدام یک فایل مشخص دارد.
-->

---

## Provided vs. yours

| Provided (do not edit) | You write |
| :-- | :-- |
| `runner.py`, `provider.py` | `client.py` |
| `config.py`, `tokens.py` | `references.py`, `schema.py` |
| `__main__.py` (CLI) | `intake.py` |
| `baseline.txt`, `schema_guided.txt` | `metrics.py`, `recommend.py` |
| data and recordings | `prompts/student_revision.txt` |
| | `tests/regression_cases.json`, `report.md` |

The judge uses its **own copy** of the provided files. Editing them changes nothing.

---

## The pipeline (workflow)

```text
 user message
     │
     ▼
 build_prompt ──(too long?)──► ContextLimitExceeded  (model never called)
     │
     ▼
 DirectClient.complete  ──►  ModelCall (text, tokens, latency)
     │
     ▼
 parse_model_output ──(bad)──► IntakeRejected (typed reason)
     │
     ▼
 validate_intake  (verify IDs against the message, compute missing_fields)
     │
     ▼
 IntakeAccepted(record)
```

---

## Three possible outcomes

| Outcome | When |
| :-- | :-- |
| `IntakeAccepted` | output parsed and validated, record is trusted |
| `IntakeRejected` | `invalid_json`, `schema_invalid`, `unsupported_intent`, `contradictory_fields` |
| `ContextLimitExceeded` | prompt would exceed 2400 input tokens |

* Errors are **values, not exceptions**
* The rest of the app can always handle the result safely

---

## Step 1: `client.py`

One chat request, one typed result, **no retries**.

* `build_request`: model, messages, `max_completion_tokens` (1 to 512)
* `complete`: send, time it, check the status
  * status not 200 → `ProviderError("http_error")`
  * no `choices[0].message` → `ProviderError("bad_response")`
* `ModelCall` keeps text, token usage, latency (only in live mode)
* Cost = `input × 0.20/1M + output × 1.25/1M`

---

## Step 2: `references.py`

A booking is `B-` + 3 digits, a room is `R-` + 2 digits.

```python
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_BOOKING = re.compile(r"(?<![A-Za-z0-9])B-([0-9]{3})(?![0-9])", re.I)
```

| Text | Result |
| :-- | :-- |
| `B-۱۰۴` | `B-104` |
| `XB-605` | not a reference |
| `B-1045`, `B-10` | not a reference |
| `B-140 ... B-104 ... B-140` | `[B-140, B-104]` (distinct, in order) |

---

## Step 3: `schema.py` (two models, two jobs)

**`ModelIntake`**: exactly what the model may return

* 4 required keys, `extra="forbid"`, `strict=True`
* extra key or wrong type → rejected

**`IntakeRecord`**: what the app trusts

* built **only by our code**, never by the model
* adds `missing_fields`

```python
REQUIRED_FIELDS = {
  "booking_status": ("booking_id",),
  "room_rules":     ("room_id", "topic"),
  "booking_policy": ("booking_id", "topic"),
  "other":          (),
}
```

---

## Step 4a: `parse_model_output`

Never raises. Checks in this order:

1) empty or `None` → `invalid_json`
2) strip a ```` ```json ```` fence (allowed)
3) not JSON (including extra text after it) → `invalid_json`
4) JSON but not an object → `schema_invalid`
5) fails the schema (missing key, extra key, wrong type, bad topic) → `schema_invalid`
6) unknown intent (`cancel_booking`) → `unsupported_intent`
7) `R-17` in `booking_id` or `B-…` in `room_id` → `contradictory_fields`

---

## Step 4b: `validate_intake`

> Keep a model-proposed ID **only if it is the single reference written in the message.**

* Invented `B-999` → dropped
* Two different bookings in the message → dropped
* ID not required by the intent → dropped (`R-31` in a `booking_policy`)
* `missing_fields` is **computed in code** from `REQUIRED_FIELDS`

```python
missing = [f for f in FIELD_ORDER
           if f in required and values[f] is None]
```

---

## Step 4c: `build_prompt` and `run_intake`

* Token budget: **2400** (estimated with `message_tokens`)
* System prompt + user message too big → `ContextLimitExceeded`, **model is not called**
* History: newest first, keep the most recent part that fits
* The user message is always the **last** message

`run_intake`: build → call once → parse → validate → `(outcome, call)`

---

## Step 5: `metrics.py`

Per row (`score_row`): `schema_valid`, `intent_match`, `id_match`, clarification label.

| Label | Meaning |
| :-: | :-- |
| `tp` | asked for clarification, and it was needed |
| `fp` | asked, but not needed |
| `fn` | needed, but not asked |
| `tn` | not needed, not asked |

`summarize`: schema validity, intent accuracy, ID accuracy, clarification precision and recall.
`breakdown`: the same, split by language, length, ID ambiguity.

---

## Step 6: choosing the model

Worst case of one attempt = `2400 × in + 512 × out`

| Model | Cost | Schema | Intent | p95 latency | Verdict |
| :-: | :-: | :-: | :-: | :-: | :-: |
| nano | 0.00112 | 0.96 | 0.92 | 1900 ms | <span class="ok">eligible</span> |
| large | 0.00489 | 0.99 | 0.95 | 3400 ms | <span class="bad">cost + latency</span> |

Limits: cost ≤ 0.00112, schema ≥ 0.95, p95 ≤ 2500 ms.
**Recommendation: nano.** (Beware of float error: compare with a tiny epsilon.)

---

## Replay mode vs. live mode

| | Replay | Live |
| :-- | :-- | :-- |
| Source | recorded staff answers | real course gateway |
| Needs key / internet | no | yes (`.env`) |
| Command | `python -m src evaluate` | `python -m src live --prompt student_revision --confirm` |
| Prompts available | baseline, schema_guided | schema_guided, student_revision |

* Live **never retries**: rerun the same command, saved cases are not resent
* Never put quotes around values in `.env`

---

## Results: baseline vs. schema_guided (dev, 24 messages)

| Prompt | Schema validity | Intent | IDs |
| :-: | :-: | :-: | :-: |
| baseline | 0.708 | 0.583 | 0.667 |
| schema_guided | **1.0** | **0.917** | **1.0** |

* Baseline invents values (`guests`, `room_info`) and sometimes answers in prose
* schema_guided lists the allowed values, so the format problems disappear
* Remaining error: `booking_status` instead of `booking_policy` (dev-10, dev-20)

---

## Targeted prompt change (`student_revision.txt`)

Goal: fix the **intent boundary** and topic guessing.

* `booking_status` = only the *state* of a booking
* A rule question about a booking → always `booking_policy`, even without an ID
* Only a room reference → `room_rules`
* `topic` only if the message clearly asks; otherwise `null`
* IDs must have exactly 3 (booking) or 2 (room) digits
* Nothing before or after the JSON

Live result: `live-04` ("Can I use the projector for my booking?") now correct.

---

## Regression cases

New messages (not in dev / heldout / live) that **lock in behavior**.

| Case | What it keeps stable |
| :-: | :-- |
| reg-01 | `B-٠٩٩` → `B-099` |
| reg-02 | room + microphone → `room_rules`, `equipment` |
| reg-03 | `B-4021` (4 digits) → no ID, ask for it |
| reg-04 | `B-120` and `B-121` → unresolved, ask |

`expected` must follow the app rules (ID present in the message, correct `missing_fields`).

---

## How to complete it: in this order

1) `references.py` → 2) `schema.py` → 3) `client.py`
4) `intake.py` → 5) `metrics.py` → 6) `recommend.py`
7) `python -m src evaluate` → read the tables
8) edit `student_revision.txt` (one theme at a time)
9) add regression cases
10) optional live run
11) fill `report.md`
12) zip and submit

Test after every step:
`python -m unittest -v test.sample_test` and `python -m unittest discover tests`

---

## Submission checklist

```bash
python -m src evaluate
python -m zipfile -c submission.zip src prompts tests evidence report.md
python -m zipfile -l submission.zip
```

* [ ] all tests pass in a **clean** virtual environment
* [ ] only `pydantic` is imported (no stray imports like `typeguard`)
* [ ] `results.csv` regenerated after the last change
* [ ] `report.md` has no `TODO`
* [ ] no `.env`, no `__pycache__` in the zip

---

## Mistakes I ran into (and fixes)

| Problem | Cause | Fix |
| :-- | :-- | :-- |
| `unknown url type: "https` | quotes in `.env` | remove the quotes |
| `No module named 'typeguard'` | editor auto-import in `references.py` | delete the line |
| `replay_mismatch` (409) | prompt or message changed before sending | pass them unchanged |

---

<!-- _class: lead -->

# Key takeaways

* The model **proposes**, the code **verifies**
* Errors are **typed values**, not crashes
* Measure first (replay), then confirm (live)
* Choose the model with **numbers**, not feelings

### Questions?

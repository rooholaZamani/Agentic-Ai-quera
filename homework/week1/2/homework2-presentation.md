---
marp: true
theme: default
paginate: true
transition: fade
header: "Homework 2 · Tools That Don't Guess"
style: |
  section { font-family: "Segoe UI", Helvetica, Arial, sans-serif; background: #0f172a; color: #e2e8f0; font-size: 28px; padding: 56px 64px; }
  section::after { color: #64748b; font-size: 18px; }
  header { color: #64748b; font-size: 16px; }
  h1 { color: #f8fafc; font-size: 1.7em; }
  h2 { color: #38bdf8; font-size: 1.25em; border-bottom: 2px solid #1e293b; padding-bottom: 6px; }
  h3 { color: #fbbf24; }
  strong { color: #fbbf24; }
  em { color: #94a3b8; }
  a { color: #38bdf8; }
  code { background: #1e293b; color: #7dd3fc; border-radius: 4px; padding: 1px 6px; font-size: 0.85em; }
  pre { background: #020617; border: 1px solid #1e293b; border-radius: 10px; font-size: 0.62em; }
  pre code { background: transparent; color: #e2e8f0; padding: 0; }
  table { font-size: 0.7em; border-collapse: collapse; }
  th { background: #1e293b; color: #38bdf8; }
  table, tr, td, th { background: transparent !important; }
  td, th { border: 1px solid #334155; padding: 6px 12px; color: #e2e8f0; }
  th { background: #1e293b !important; color: #38bdf8; }
  tr:nth-child(even) td { background: #111c33 !important; }
  .hljs-keyword, .hljs-literal { color: #c084fc; } .hljs-string { color: #86efac; }
  .hljs-comment { color: #64748b; } .hljs-number { color: #fbbf24; }
  .hljs-title, .hljs-built_in { color: #7dd3fc; } .hljs-attr { color: #7dd3fc; }
  li { margin: 0.25em 0; }
  section.lead { text-align: center; justify-content: center; }
  section.lead h1 { font-size: 2.3em; color: #38bdf8; }
  section.small { font-size: 24px; }
  section.small pre { font-size: 0.72em; }
  blockquote { border-left: 5px solid #fbbf24; background: #1e293b; color: #e2e8f0; padding: 8px 20px; border-radius: 0 8px 8px 0; font-size: 0.85em; }
  .ok { color: #4ade80; } .bad { color: #f87171; }
---

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _header: "" -->

# Tools That Don't Guess

### Homework 2 · Tool contracts, strict dispatcher, routing guard

*LangChain · Pydantic · Evidence-based evaluation*

<!--
Presenter note: one sentence goal. "We make an LLM's tool use safe: the model only proposes, our code decides."
Use arrow keys. Bullets appear one by one (fragments). Press P for presenter view if exported as HTML.
-->

---

## 1 · The problem

An LLM that calls tools **guesses**:

* It uses a **booking id** (`B-104`) as a **room id**
* It writes `B402` instead of `B-402`, or topic `guests` instead of `guest_access`
* It calls a **room tool** for a booking question
* It invents a tool name like `lookup_booking`
* The database fails, and the **raw error leaks** to the user (host, port)

> Goal: make every one of these fail **early, safely and with a short message**.

<!--
All five examples are real rows in data/recordings/ambiguous.jsonl and data/execution_failures.jsonl.
-->

---

## 2 · The core idea

**The model only proposes. Our code decides.**

* Model → *"I'd like to call `get_room_rules(room_id='B-104', ...)`"*
* **Routing guard** → is this the right tool, with the verified values?
* **Dispatcher** → is the tool known? are the arguments valid?
* **Database** → read the record (or fail safely)
* **Result check** → is the stored record valid?
* Back to the model → short **compact JSON** with the same call id

*Each layer catches exactly one kind of error and returns a short, safe message.*

---

## 3 · What the assignment asks (5 parts)

| # | Part | File | Our job |
| :-: | :-- | :-- | :-- |
| 1 | **Tool contract** | `contracts.py` | Argument and result schemas, tool descriptions, schema export |
| 2 | **LangChain tools** | `tools.py` | Two `StructuredTool`s that run through the dispatcher |
| 3 | **Dispatcher** | `dispatcher.py` | 5 error codes, safe messages, lookup counting |
| 4 | **Routing** | `routing.py` | Booking question starts with the booking; verified args |
| 5 | **Evaluation + evidence** | `evaluate.py`, tests, `report.md` | Scores, matrix, regression tests, report |

*We only edit these files. Everything else in the starter project is provided.*

---

<!-- _class: small -->

## 4 · The starter project

```text
tool-contracts
├── data/        13 bookings · 12 room rules · 24 routing cases
│                24 argument fixtures · 8 failure fixtures · 3 live cases
│                catalogs/ (ambiguous, precise) · recordings/ (model answers)
├── src/
│   ├── provided:  config  stores  replay  catalogs  live  runner  intake  schema
│   └── OURS:      contracts  tools  dispatcher  routing  evaluate
├── tests/  test_public.py   test_routing_regressions.py (OURS)
├── test/   sample_test.py   (one check per step)
└── report.md (OURS)
```

* `stores.py` = booking and rule database + **`FaultPlan`** (breaks records on purpose)
* `replay.py` = recorded model proposals · `catalogs.py` = two staff tool catalogues

---

## 5 · Five layers, five error codes

| Layer | Code | Lookups |
| :-- | :-- | :-: |
| 1 · Routing guard | `BOOKING_FIRST` and friends | 0 |
| 2 · Tool name | `UNKNOWN_TOOL` | 0 |
| 3 · Argument check | `INVALID_ARGUMENTS` | 0 |
| 4 · Database read | `NOT_FOUND` · `TEMPORARY_FAILURE` | 1 |
| 5 · Result check | `INVALID_RESULT` | 1 |

* The **first** check that fails decides the result
* A failed lookup **still counts** as one lookup
* **No retries.** Messages are fixed and short

---

## 6 · Workflow: one tool call

* **1.** User message → intake → trusted `IntakeRecord` (`run_intake`)
* **2.** Model proposal → `first_proposal()` (dict or `None`)
* **3.** `check_route(record, proposal)` → `dispatch` / `clarify` / `no_call` / `reject`
* **4.** `Dispatcher.run(name, args, call_id)` → `ToolResult`
* **5.** `ToolResult.content()` → compact JSON, max **120 tokens**
* **6.** `ToolResult.to_message()` → `ToolMessage` with the **same call id**

> Rejected or clarified calls never reach the database: **0 lookups**.

---

## 7 · Example: a correct call

`get_room_rules(room_id='R-17', topic='guest_access')`

```json
{"status":"ok","data":{"rule_id":"RR-17-GUEST","room_id":"R-17",
 "topic":"guest_access","rule":{"kind":"guest_limit","max_guests":1,"requires_host":true}}}
```

* Router: `dispatch` → args valid → **1 lookup** → record valid → `ok`
* `ToolMessage.tool_call_id` = the model's call id
* `ToolMessage.artifact` = the full `ToolResult` object

---

## 8 · Example: the four ways to fail

| Call | Layer | Code | Lookups |
| :-- | :-- | :-- | :-: |
| `get_room_rules(room_id='B-104', ...)` | arguments | `INVALID_ARGUMENTS` | **0** |
| `lookup_booking(id='B-104')` | tool name | `UNKNOWN_TOOL` | **0** |
| `get_booking('B-999')` | database | `NOT_FOUND` | **1** |
| `get_booking('B-140')` with `room_id: 17` | result check | `INVALID_RESULT` | **1** |

*And a booking question answered with `get_room_rules` is rejected by the router: `BOOKING_FIRST`.*

---

## 9 · Routing rules (first match wins)

| # | If | Decision | Reason |
| :-: | :-- | :-- | :-- |
| 1 | `missing_fields` not empty | `clarify` | `MISSING_REFERENCE` |
| 2 | intent is `other` | `no_call` | `OTHER_INTENT` |
| 3 | no proposal | `no_call` | `NO_PROPOSAL` |
| 4 | tool name unknown | `dispatch` | *(dispatcher says UNKNOWN_TOOL)* |
| 5 | booking question, tool ≠ `get_booking` | `reject` | `BOOKING_FIRST` |
| 6 | booking question, `booking_id` differs | `reject` | `UNVERIFIED_ARGUMENT` |
| 7 | room question, tool ≠ `get_room_rules` | `reject` | `WRONG_TOOL` |
| 8 | room question, `room_id`/`topic` differs | `reject` | `UNVERIFIED_ARGUMENT` |
| 9 | otherwise | `dispatch` | |

---

## 10 · What we hand in

* **`src/`** with five completed files
* **`tests/`** with `test_routing_regressions.py` (at least 2 `test_regression_*`)
* **`evidence/`** with `tool_schemas.json` and `routing_and_errors.csv` (62 rows)
* **`report.md`** with four sections, at least 30 words each, no `TODO`
* **`submission.zip`** built by `python -m zipfile -c submission.zip src tests evidence report.md`

*The judge re-runs our code on hidden ids and fault combinations, so the matrix must be reproducible.*

---

<!-- _class: lead -->

# How to complete it

### Step by step · the same order as the code

---

<!-- _class: small -->

## Step 1 · `contracts.py`

Strict types: no value conversion, `rule` is a discriminated union.

```python
class _Result(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class GetBookingArgs(_Args):
    booking_id: str = Field(pattern=BOOKING_ID)

class RuleResult(_Result):
    rule_id: str = Field(pattern=RULE_ID)
    topic: Topic
    rule: Annotated[Union[GuestLimitRule, EquipmentListRule, LocalHoursRule],
                    Field(discriminator="kind")]

    @model_validator(mode="after")
    def _kind_matches_topic(self):
        if self.rule.kind != KIND_FOR_TOPIC[self.topic]:
            raise ValueError("kind does not match topic")
        return self
```

*Also: two precise descriptions, and `export_tool_schemas()` returning `{"tools": [...]}`.*

---

<!-- _class: small -->

## Step 2 and 3 · `tools.py` and `dispatcher.py`

```python
def run(self, name, args, call_id="direct"):
    if name not in CONTRACTS:
        return fail("UNKNOWN_TOOL")                       # 0 lookups
    try:    parsed = args_model.model_validate(args)
    except ValidationError:
        return fail("INVALID_ARGUMENTS")                  # 0 lookups
    try:    record = store.get(...)                       # 1 lookup
    except TransientBackendError:
        return fail("TEMPORARY_FAILURE")                  # safe text only
    if record is None:
        return fail("NOT_FOUND")
    try:    data = result_model.model_validate(record).model_dump(mode="json")
    except ValidationError:
        return fail("INVALID_RESULT")
    return ToolResult(..., status="ok", data=data, lookups=1)
```

* `content()` → `json.dumps(body, separators=(",", ":"))`
* Tools: `StructuredTool.from_function(..., response_format="content_and_artifact")`

---

<!-- _class: small -->

## Step 4 · `routing.py`

```python
def check_route(record, proposal):
    if record.missing_fields:     return clarify("MISSING_REFERENCE")
    if record.intent == "other":  return no_call("OTHER_INTENT")
    if proposal is None:          return no_call("NO_PROPOSAL")
    if name not in TOOL_NAMES:    return dispatch(proposal)  # dispatcher: UNKNOWN_TOOL

    if record.intent in ("booking_status", "booking_policy"):
        if name != "get_booking":              return reject("BOOKING_FIRST")
        if args["booking_id"] != record.booking_id:
                                               return reject("UNVERIFIED_ARGUMENT")
    else:  # room_rules
        if name != "get_room_rules":           return reject("WRONG_TOOL")
        if room_id or topic != record values:  return reject("UNVERIFIED_ARGUMENT")
    return dispatch(proposal)
```

*Compare with the verified **record**, never with what the model "meant".*

---

<!-- _class: small -->

## Step 5 · `evaluate.py`

* `evaluate_proposal` → `first_proposal` → `check_route` → (if dispatch) `Dispatcher.run` on fresh stores
* `evaluate_failure` → run one fault fixture with `FaultPlan` (no router)
* `score_catalog` → average over replay rows of one catalogue, 4 digits

| Column | Meaning |
| :-- | :-- |
| `route_action` | the router's decision |
| `status` | `ok` / error code · `REJECTED:<reason>` · `CLARIFY` · `NO_CALL` |
| `args_valid` | contract check, `None` if no proposal or unknown tool |
| `tool_correct` / `no_call_correct` | only one of them is set per case, else `None` |

---

<!-- _class: small -->

## Step 6 · Regression tests

Rebuild two **real** failures and check: right decision, **0 lookups**.

```python
def test_regression_first_failure(self):        # rt-10
    record = {"intent": "booking_policy", "booking_id": "B-140",
              "room_id": None, "topic": "guest_access", "missing_fields": []}
    proposal = {"name": "get_room_rules", "id": "c1",
                "args": {"room_id": "B-140", "topic": "guest"}}
    decision, lookups = route(record, proposal)
    self.assertEqual((decision.action, decision.reason, lookups),
                     ("reject", "BOOKING_FIRST", 0))
```

* Second test: `rt-14`, `B402` instead of `B-402` → `UNVERIFIED_ARGUMENT`

---

## Step 7 · Run and check

```bash
python -m unittest -v test.sample_test        # one test per step
python -m unittest discover tests             # public + regression tests
python -m src evidence                        # schemas.json + 62-row CSV + score table
```

| catalogue | cases | tool choice | valid args | no-call acc. | no-call lookups |
| :-: | :-: | :-: | :-: | :-: | :-: |
| ambiguous | 24 | 0.6667 | 0.6667 | 0.3333 | 0 |
| precise | 24 | 0.9444 | 1.0 | 0.8333 | 0 |

*Precise tool schemas make the model choose better. The router keeps lookups at **0** on no-call cases for both.*

---

## Step 8 · Live comparison (optional, shared quota)

```bash
python -m src live             # preview only: sends nothing
python -m src live --confirm   # about 6 attempts, stops at the first error
python -m src evidence         # rebuild the CSV with live rows
```

* Fill `.env` from the course team. **Never put `.env` in the zip**
* Rerun after an error: saved cases are **not** sent again
* Change a tool description → those cases are sent again, so **finish steps 1–6 first**
* Without a live log, rows use the staff recordings. Say which in the report

---

## Step 9 and 10 · Report and submit

**`report.md` — four sections (30+ words each)**

* **Two contract changes** and the effect of each
* **Catalogue comparison** on replay, with the table numbers
* **Live comparison**, saying each row's mode
* **One error and the responsible layer** (e.g. `B-999` → `NOT_FOUND`, database)

```bash
find . -name __pycache__ -type d -prune -exec rm -rf {} +
python -m zipfile -c submission.zip src tests evidence report.md
python -m zipfile -l submission.zip      # no __pycache__, no .env
```

---

<!-- _class: lead -->

# Summary

### The model **proposes**.
### The contract, the router and the dispatcher **decide**.
### Every error has **one layer**, **one code**, **one short message**.

*Questions?*

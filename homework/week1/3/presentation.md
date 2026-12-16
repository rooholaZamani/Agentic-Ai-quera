---
marp: true
theme: default
paginate: true
transition: fade
style: |
  section { font-size: 26px; }
  section.small { font-size: 22px; }
  table { font-size: 20px; }
  pre { font-size: 17px; }
  h1 { color: #1a5fb4; }
  h2 { color: #1a5fb4; }
---

# The Agent That Knows Where to Stop

Homework 3: a bounded tool-calling agent (LangChain)

* A booking assistant that **looks things up**, **checks itself**, and **stops safely**
* Not "smart at any cost": **safe and provable**

<!--
Goal of the talk: (1) what the homework asks, (2) how the project works, (3) how I completed it.
-->

---

## The idea in one sentence

An LLM may *propose* actions. **Our code decides** what is allowed to run, how often, and what may be said to the user.

* The model never talks to the database
* The model never writes the final user text
* Every run ends in a **named reason**: answered, or a safe failure
* Every step is written to a **trace** we can audit

<!--
Think of the model as an intern who suggests next steps; the application is the manager who approves or refuses.
-->

---

## The domain: a campus booking desk

| Data | Example |
| :-- | :-- |
| Booking | `B-104`: room `R-17`, active, host not listed, 11:00 |
| Room rule | `R-17` / `guest_access`: max 1 guest, host required |
| Topics | `guest_access`, `equipment`, `access_hours` |

Question: *"Can I bring a guest to booking B-104?"*

* Needs the **booking** first (to learn the room)
* Then the **room rule** for that room
* This is a **dependent call**: step 2 needs a result of step 1

---

## What the homework requires

* **Complete two files**: `src/resolution.py` and `src/agent.py`
* **Bounded loop**: max 4 model turns, max 3 tool attempts, one tool call per turn
* **Check every proposal** before running it
* **Retry** only temporary errors, only once
* **Validate the final answer** against real facts
* **Trace** each run and produce **evidence files**
* **Regression fixture** for a bug + **live runs** + **report**

---

## Files: provided vs yours

| Provided (do not edit) | You write |
| :-- | :-- |
| `policy.py` (decision table) | `src/resolution.py` |
| `dispatcher.py`, `stores.py`, `tools.py` | `src/agent.py` |
| `routing.py`, `contracts.py`, `schema.py` | `tests/regression_fixture.json` |
| `runner.py`, `live.py`, `fake_model.py` | `report.md` |
| `trace_schema.py`, `agent_types.py` | `evidence/` (generated) |

---

## Big picture

```
conversations.jsonl --> runner.run_conversation
                          | builds clock, stores, dispatcher, fake model
                          v
                   agent.run_agent        <-- YOUR CODE
                          v
                      RunResult
                          v
        evidence/outcomes.csv + evidence/traces.jsonl
```

* Tests use a **scripted fake model**: no network, fully repeatable
* Live mode uses the real model, **records** its turns, and replays them later

---

## The two tools

```
get_booking(booking_id)        -> room_id, status, host_listed, start time
get_room_rules(room_id, topic) -> rule_id + typed rule
```

* Arguments are **validated before** any lookup
* Results are **validated after** the lookup
* Errors are typed: `NOT_FOUND`, `TEMPORARY_FAILURE`, `INVALID_RESULT`, ...
* Internal error details **never** reach the model

---

## The agent loop (core of the homework)

```
run_agent
 |- clarification needed?  --> stop (0 model turns)
 |- loop (max 4 turns):
 |    call model --------------- fails --> PROVIDER_FAILURE
 |    no tool call --> check final answer --> ANSWERED / safe stop
 |    tool call --> check proposal --> run tool (retry once)
 |                  update facts --> next turn
 '- turns used up --> TURN_LIMIT
```

* **Facts** = only what the tools really returned in this run

---

## Guard 1: check every proposal

Before running a tool call, in this order:

* more than one call in a turn? -> `MULTIPLE_CALLS`
* unknown tool? -> `UNKNOWN_TOOL`
* bad arguments? -> `INVALID_ARGUMENTS`
* same call as before (any argument order)? -> `REPEATED_CALL`
* wrong order or guessed value? -> `BINDING_VIOLATION`

Any rejection **ends the run safely**. Nothing is executed.

<!--
BINDING: the first call must be get_booking with the id from the intake. The room for get_room_rules must be the one returned by get_booking, not a guess.
-->

---

## Guard 2: retries and limits

```
attempt 1 -> TEMPORARY_FAILURE
attempt 2 (retry, no new model turn)
   ok            -> continue
   fails again   -> TOOL_FAILURE
```

* At most **3 tool attempts** per run, then `TOOL_LIMIT`
* `NOT_FOUND` on a booking -> `RECORD_NOT_FOUND` (no guessing a room)
* `NOT_FOUND` on a rule -> normal: decision becomes **unknown**
* Broken record -> `INVALID_RESULT` -> `TOOL_FAILURE`

---

## Guard 3: validate the final answer

The model answers with JSON: `kind`, `decision`, `evidence_ids`, `message`.

* Parse failure -> `INVALID_ANSWER`
* Then `validate_resolution` checks:
  * `kind` fits the intent
  * `decision` equals `policy.decide(booking, rule)`
  * `evidence_ids` are exactly the records the decision relies on
* Mismatch -> `UNSUPPORTED_ANSWER`
* The **user text is built by code** (`render_message`), not copied from the model

---

## Decision table (provided `policy.py`)

| Check (in order) | Result |
| :-- | :-- |
| Booking cancelled | denied `BOOKING_CANCELLED` |
| No rule found | unknown `RULE_NOT_FOUND` |
| Guests limit = 0 | denied `GUESTS_NOT_ALLOWED` |
| Host required, none listed | denied `HOST_REQUIRED` |
| Otherwise guest rule | allowed `GUEST_ALLOWED` |
| Start inside hours | allowed `WITHIN_HOURS` |
| Start outside hours | denied `OUTSIDE_HOURS` |
| Equipment present / none | allowed / denied |

---

## Trace: the audit log

```
run_start
model_turn
tool_proposal  [proposal_rejected]
tool_attempt -> tool_result   (repeats on retry)
model_turn ...
final_answer (valid | invalid)
terminal (status, reason)
```

* `seq` counts 0, 1, 2, ...; time comes from the run clock
* `check_run` verifies the trace is well formed
* Written to `evidence/traces.jsonl`

---

## Example: sc-01 (success)

```
Q: B-104, guest_access
turn 1: get_booking(B-104)     -> room R-17, host not listed
turn 2: get_room_rules(R-17, guest_access)  -> host required
turn 3: final JSON             -> checked against policy
```

* Result: **denied / HOST_REQUIRED**
* Evidence: `B-104`, `RR-17-GUEST`
* 3 model turns, 2 tool attempts

---

## Example: sc-09 (recoverable error)

```
get_booking(B-215)  -> TEMPORARY_FAILURE
retry               -> ok
get_room_rules(R-22, access_hours) -> ok
answer              -> allowed / WITHIN_HOURS
```

* 3 tool attempts, still **ANSWERED**
* The internal DB error text never reaches the model

---

## All the ways a run ends

| Reason | When |
| :-- | :-- |
| `ANSWERED` | valid, checked answer |
| `CLARIFICATION_REQUIRED` | missing id, or intent `other` |
| `RECORD_NOT_FOUND` | booking does not exist |
| `TOOL_FAILURE` / `TOOL_LIMIT` | repeated backend failure / 3 attempts used |
| `REPEATED_CALL` / `INVALID_PROPOSAL` | repeated, wrong, or guessed call |
| `INVALID_ANSWER` / `UNSUPPORTED_ANSWER` | not JSON / disagrees with facts |
| `PROVIDER_FAILURE` / `TURN_LIMIT` | model error / 4 turns used |

---

## Live runs

* Real model through the course gateway, recorded turn by turn
* Saved in `evidence/live_runs.jsonl`, then **replayed through our code**
* Weekly allowance is small: use preview first, then `--confirm`

| Run | Result |
| :-- | :-- |
| lv-01 | provider timeout -> safe stop (`PROVIDER_FAILURE`) |
| lv-01-r2 | right decision but evidence incomplete -> `UNSUPPORTED_ANSWER` |
| lv-02 | `ANSWERED`: allowed / `GUEST_ALLOWED` |

<!--
Key message: even a real model can be nearly right. Our validator is what makes the system safe.
-->

---

# How to complete it

Step by step

---

## Steps 1 to 4: code and tests

* **1. Setup**: venv, `pip install -r requirements.txt`, run from the project folder
* **2. `resolution.py`**: `FinalAnswer`, `parse_final_answer`, `validate_resolution`, `render_message`
* **3. `agent.py`**: `_Run`, `_execute`, `_binding_ok`, `_finish_answer`, `run_agent`
* **4. Test**:

```
python -m unittest -v test.sample_test
python -m unittest discover tests
python -m src suite
```

---

## Steps 5 to 8: evidence and delivery

* **5. Regression fixture**: reproduce one real bug, add it to `tests/regression_fixture.json`, explain it in `fixes`
* **6. Live**: `pip install -r requirements-live.txt`, fill `.env`, then:

```
python -m src live --case lv-01 --confirm
python -m src live --case lv-02 --confirm
python -m src suite
```

* **7. `report.md`**: 5 sections, cite `case_id` and `seq`
* **8. Zip**: `python -m zipfile -c submission.zip src tests evidence report.md`

---

<!-- _class: small -->

## Final checklist

* All 20 scripted cases match their `expected` values
* Both test suites pass
* `evidence/` has `outcomes.csv`, `traces.jsonl`, `live_runs.jsonl`
* `report.md` has no `TODO`
* Zip contains only `src/`, `tests/`, `evidence/`, `report.md`
* No `__pycache__`, no `.env` (API key), no nested zip
* Check with `python -m zipfile -l submission.zip`

---

## Takeaways

* The model **proposes**, the application **disposes**
* Every limit, retry and stop reason is **explicit and tested**
* Answers are accepted only when **backed by evidence**
* A safe "I stop here" is a feature, not a failure

# Questions?

# Project Flow: tool-contracts (Homework 2)

Legend: **[you]** = file you complete, **[given]** = provided, do not edit.

## 1. One tool call, end to end

```mermaid
flowchart TD
    M[User message] --> IN["[given] intake.py: run_intake / build_prompt / validate_intake"]
    IN --> REC["schema.py: IntakeRecord (trusted record + missing_fields)"]
    M --> MODEL["Model proposal: live.py propose() or replay.py load_recordings()"]
    MODEL --> FP["replay.py: first_proposal() -> dict or None"]
    REC --> RT
    FP --> RT["[you] routing.py: check_route() -> RouteDecision"]
    RT -->|dispatch| DP["[you] dispatcher.py: Dispatcher.run()"]
    RT -->|clarify / no_call / reject| STOP[No store lookup]
    DP --> C1{name in CONTRACTS?}
    C1 -->|no| E1[UNKNOWN_TOOL, 0 lookups]
    C1 -->|yes| C2{"contracts.py: GetBookingArgs / GetRoomRulesArgs valid?"}
    C2 -->|no| E2[INVALID_ARGUMENTS, 0 lookups]
    C2 -->|yes| ST["[given] stores.py: BookingStore.get / RuleStore.get"]
    ST -->|TransientBackendError| E3[TEMPORARY_FAILURE, 1 lookup]
    ST -->|None| E4[NOT_FOUND, 1 lookup]
    ST -->|record| C3{"contracts.py: BookingResult / RuleResult valid?"}
    C3 -->|no| E5[INVALID_RESULT, 1 lookup]
    C3 -->|yes| OK[ToolResult ok, 1 lookup]
    OK --> MSG["ToolResult.content() + to_message() -> ToolMessage"]
```

## 2. Who owns which error

| Layer | File / function | Code or decision | Lookups |
| :-- | :-- | :-- | :-: |
| Routing guard | `routing.check_route` | `MISSING_REFERENCE`, `OTHER_INTENT`, `NO_PROPOSAL`, `BOOKING_FIRST`, `WRONG_TOOL`, `UNVERIFIED_ARGUMENT` | 0 |
| Tool name | `Dispatcher.run` | `UNKNOWN_TOOL` | 0 |
| Argument validation | `Dispatcher.run` + `contracts.Get*Args` | `INVALID_ARGUMENTS` | 0 |
| Database read | `Dispatcher.run` + `stores.*.get` | `TEMPORARY_FAILURE`, `NOT_FOUND` | 1 |
| Result validation | `Dispatcher.run` + `contracts.*Result` | `INVALID_RESULT` | 1 |

Each layer catches one kind of error and returns a short, fixed, safe message.

## 3. Router decision order (`routing.check_route`)

```
1 missing_fields not empty          -> clarify   MISSING_REFERENCE
2 intent == other                   -> no_call   OTHER_INTENT
3 no proposal                       -> no_call   NO_PROPOSAL
4 tool name unknown                 -> dispatch  (dispatcher says UNKNOWN_TOOL)
5 booking intent, tool != get_booking      -> reject BOOKING_FIRST
6 booking intent, booking_id differs       -> reject UNVERIFIED_ARGUMENT
7 room intent, tool != get_room_rules      -> reject WRONG_TOOL
8 room intent, room_id or topic differs    -> reject UNVERIFIED_ARGUMENT
9 otherwise                         -> dispatch  (call = the proposal)
```

## 4. Where each piece lives

| Concept | File | Function / class |
| :-- | :-- | :-- |
| Id patterns, kind-for-topic map | `contracts.py` | `BOOKING_ID`, `ROOM_ID`, `RULE_ID`, `HHMM`, `TEHRAN_TIME`, `KIND_FOR_TOPIC` |
| Tool arguments | `contracts.py` | `GetBookingArgs`, `GetRoomRulesArgs` |
| Tool results | `contracts.py` | `BookingResult`, `RuleResult`, `GuestLimitRule`, `EquipmentListRule`, `LocalHoursRule` |
| Contract table, schema export | `contracts.py` | `CONTRACTS`, `export_tool_schemas` |
| LangChain tools | `tools.py` | `build_tools` -> `StructuredTool` x2 |
| Model-facing text and message | `dispatcher.py` | `ToolResult.content`, `ToolResult.to_message` |
| Safe execution | `dispatcher.py` | `Dispatcher.run`, `Dispatcher.dispatch`, `ToolError`, `ToolResult` |
| Routing | `routing.py` | `check_route`, `RouteDecision` |
| Scoring | `evaluate.py` | `expected_action`, `args_valid`, `evaluate_proposal`, `evaluate_failure`, `score_catalog` |
| Data and faults | `stores.py` | `BookingStore`, `RuleStore`, `FaultPlan`, `TransientBackendError`, `load_stores` |
| Recorded proposals | `replay.py` | `load_recordings`, `first_proposal`, `to_ai_message` |
| Staff catalogues | `catalogs.py` | `load_catalog("ambiguous" / "precise")` |
| Intake | `intake.py`, `schema.py` | `run_intake`, `IntakeRecord`, `ModelIntake` |
| Evidence / live | `runner.py`, `live.py`, `__main__.py` | `replay_rows`, `failure_rows`, `live_rows`, `write_matrix`, `write_schemas`, `run_live`, `propose` |

## 5. What `python -m src evidence` does

```
__main__.main
 |- runner.replay_rows()    2 catalogues x 24 routing_cases.jsonl           -> 48 rows
 |     evaluate.evaluate_proposal
 |       replay.first_proposal -> routing.check_route
 |       if dispatch: load_stores() + Dispatcher.run
 |- runner.failure_rows()   8 execution_failures.jsonl                      -> 8 rows
 |     evaluate.evaluate_failure -> FaultPlan -> Dispatcher.run
 |- runner.live_rows()      3 cases x (ambiguous, student)                  -> 6 rows
 |     evidence/live_log.jsonl, else staff_live.jsonl, else "skipped"
 |- runner.write_schemas()  contracts.export_tool_schemas -> evidence/tool_schemas.json
 |- runner.write_matrix()   -> evidence/routing_and_errors.csv   (62 rows, 11 columns)
 '- runner.summary_markdown() -> evaluate.score_catalog per catalogue -> printed table
```

## 6. What `python -m src live --confirm` does

```
runner.run_live
 |- config.gateway_env()         .env: COURSE_API_BASE_URL, COURSE_API_KEY, COURSE_MODEL
 |- runner.live_catalogs()       ambiguous = catalogs.load_catalog | student = tools.build_tools
 |- live.request_digest()        same digest already in live_log.jsonl -> skip
 |- live.propose()               one model call per missing pair, no retry
 '- runner.append_jsonl()        saved at once; the first failure stops the batch
```

## 7. Build and check order

```
contracts.py -> dispatcher.py -> tools.py -> routing.py -> evaluate.py
   -> tests/test_routing_regressions.py
   -> python -m src evidence  -> (optional) python -m src live --confirm -> python -m src evidence
   -> report.md -> delete __pycache__ -> python -m zipfile -c submission.zip src tests evidence report.md
```

| Step | Sample test (`python -m unittest -v test.sample_test`) |
| :-: | :-- |
| 1 | `test_step1_contracts_validate_arguments_and_results` |
| 2 | `test_step2_tools_are_named_like_the_contracts` |
| 3 | `test_step3_dispatcher_finds_a_booking` |
| 4 | `test_step4_booking_question_starts_with_the_booking` |
| 5 | `test_step5_evidence_files_exist` (run `python -m src evidence` first) |

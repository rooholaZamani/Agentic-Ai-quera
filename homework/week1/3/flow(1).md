# Project Flow (files, classes, functions)

## 1. Big picture

```
data/conversations.jsonl ──► runner.run_conversation(conv)
                               │  builds: FakeClock, FaultPlan, BookingStore, RuleStore,
                               │          Dispatcher, ScriptedChatModel, Limits
                               ▼
                        agent.run_agent(case_id, intake, model, dispatcher, clock, limits)  ◄── YOU
                               ▼
                        RunResult (agent_types.py) ──► runner.write_evidence()
                                                         ├─ evidence/outcomes.csv  (outcome_row)
                                                         └─ evidence/traces.jsonl  (trace_lines)
```

Live mode: `__main__.py live` → `runner.run_live` → `live.live_model()` (RecordingChatModel records turns) → same `run_agent` → saved to `evidence/live_runs.jsonl` → replayed by `suite`.

## 2. Inside `run_agent` (agent.py)

```
run_agent
 ├─ IntakeRecord.model_validate(intake)                      schema.py
 ├─ _Run.emit("run_start")                                   trace_schema.TraceEvent
 ├─ missing_fields or intent == other ?  ──► finish(CLARIFICATION_REQUIRED)   (0 model turns)
 ├─ model.bind_tools(build_tools(dispatcher))                tools.py (StructuredTool x2)
 ├─ messages = [SystemMessage(AGENT_SYSTEM_PROMPT), HumanMessage(record json)]   config.py
 └─ LOOP while run.turns < limits.max_model_turns
     ├─ llm.invoke(messages) ── exception ──► PROVIDER_FAILURE
     ├─ emit model_turn (+ usage)
     ├─ no tool_calls ──► _finish_answer ─────────────────────────────┐
     └─ tool call:                                                    │
         emit tool_proposal                                           │
         ├─ >1 calls                    ► reject MULTIPLE_CALLS       │
         ├─ name not in TOOL_NAMES      ► reject UNKNOWN_TOOL         │
         ├─ args fail CONTRACTS model   ► reject INVALID_ARGUMENTS    │
         ├─ (name, sorted args) in done ► REPEATED_CALL               │
         ├─ _binding_ok == False        ► reject BINDING_VIOLATION    │
         │     (1st call: routing.check_route; later: room from get_booking)
         ├─ _execute()  (agent.py)                                    │
         │     loop: tool_attempt → dispatcher.run → tool_result      │
         │     TEMPORARY_FAILURE → retry once → else TOOL_FAILURE     │
         │     attempts >= max_tool_attempts → TOOL_LIMIT             │
         ├─ result handling:                                          │
         │     ok                 → facts.booking / facts.rule        │
         │     rule NOT_FOUND     → facts.rule_missing = True         │
         │     booking NOT_FOUND  → RECORD_NOT_FOUND                  │
         │     other error        → TOOL_FAILURE                      │
         └─ messages += [AIMessage, ToolMessage(result.to_message())] │
 end loop ──► TURN_LIMIT                                              │
                                                                      ▼
 _finish_answer (agent.py)
   resolution.parse_final_answer(text)       None ► INVALID_ANSWER
   resolution.validate_resolution(...)       None ► UNSUPPORTED_ANSWER
        ├─ policy.decide(booking, rule)  (booking_policy)
        ├─ evidence ids == ids received
        └─ render_message(...)  (Persian, from codes + facts only)
   ► ANSWERED
 every exit goes through _Run.finish(reason) → emit terminal → RunResult
```

## 3. Tool execution path

```
model tool call ─► tools.build_tools (StructuredTool, schemas from contracts.py)
agent._execute ─► dispatcher.Dispatcher.run(name, args, call_id)
                    ├─ name in TOOL_NAMES?            else UNKNOWN_TOOL
                    ├─ args_model.model_validate      else INVALID_ARGUMENTS   (no lookup)
                    ├─ stores.BookingStore.get / RuleStore.get   (lookups++, clock +25ms, FaultPlan)
                    │     TransientBackendError → TEMPORARY_FAILURE (generic message only)
                    │     None → NOT_FOUND
                    └─ result_model.model_validate    else INVALID_RESULT
                 returns ToolResult ─► .to_message() = ToolMessage (same call id)
```

## 4. Trace event order (trace_schema.py)

```
run_start
model_turn(turn)
tool_proposal(turn, call_id, tool, args)
   [proposal_rejected(turn, call_id, tool, reason)] ► terminal
tool_attempt(attempt=1..3)  → tool_result(status = "ok" | error code)   (repeats on retry)
model_turn ... (next turn)
final_answer(status = valid | invalid)
terminal(status, reason)
```
`seq` = 0,1,2,... ; `t_ms` from `clock.now_ms()`; validated by `trace_schema.check_run`.

## 5. Stop reasons ↔ cases

| Reason | Case | Where decided |
| :-- | :-- | :-- |
| ANSWERED | sc-01..04, 06, 07, 09 | `_finish_answer` |
| CLARIFICATION_REQUIRED | sc-08 | start of `run_agent` |
| RECORD_NOT_FOUND | sc-05 | result handling |
| TOOL_FAILURE | sc-10, sc-18 | `_execute` / result handling |
| TOOL_LIMIT | sc-11 | `_execute` |
| REPEATED_CALL | sc-12, sc-13 | `done` set check |
| INVALID_PROPOSAL | sc-16, sc-17 | `_binding_ok` / validation |
| UNSUPPORTED_ANSWER | sc-14, sc-15 | `validate_resolution` |
| INVALID_ANSWER | sc-19 | `parse_final_answer` |
| PROVIDER_FAILURE | sc-20 | `llm.invoke` exception |
| TURN_LIMIT | (limits.max_model_turns) | after loop |

## 6. Typical dependent run (sc-01)

```
intake booking_policy B-104 / guest_access
turn 1: get_booking(B-104)        → facts.booking (room R-17, host_listed false)
turn 2: get_room_rules(R-17, guest_access) → facts.rule (RR-17-GUEST, requires_host)
turn 3: final JSON  → decide() = denied / HOST_REQUIRED, evidence [B-104, RR-17-GUEST] → ANSWERED
```

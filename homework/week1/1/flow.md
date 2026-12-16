# Homework 1 – Flow Maps

## 1) Implementation order (what to write, in which order)

```mermaid
flowchart TD
    A["1. src/references.py<br/>normalize_digits<br/>canonical_reference<br/>is_booking_id / is_room_id<br/>extract_references"]
    B["2. src/schema.py<br/>ModelIntake<br/>IntakeRecord"]
    C["3. src/intake.py<br/>parse_model_output<br/>validate_intake"]
    D["4. src/intake.py<br/>build_prompt"]
    E["5. src/client.py<br/>DirectClient.build_request<br/>DirectClient.complete<br/>ModelCall.estimated_cost_usd"]
    F["6. src/intake.py<br/>run_intake"]
    G["7. src/metrics.py<br/>score_row<br/>summarize<br/>breakdown"]
    H["8. src/recommend.py<br/>worst_case_cost<br/>recommend_model"]
    I["9. python -m src evaluate<br/>evidence/results.csv"]
    J["10. prompts/student_revision.txt<br/>tests/regression_cases.json"]
    K["11. Optional live check<br/>python -m src live --prompt student_revision"]
    L["12. report.md<br/>then zip submission"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
    J -. "re-run evaluate after prompt change" .-> I
```

## 2) Runtime flow (what happens for one message)

```mermaid
flowchart TD
    M["User message"] --> BP["intake.build_prompt<br/>(tokens.message_tokens)"]
    BP -->|"over budget"| CL["ContextLimitExceeded<br/>no model call"]
    BP -->|"fits"| CC["client.DirectClient.complete<br/>build_request -> transport.post_json"]
    CC -->|"status != 200"| PE["ProviderError<br/>http_error / bad_response"]
    CC --> MC["ModelCall<br/>text, tokens, latency, cost"]
    MC --> PM["intake.parse_model_output"]
    PM -->|"bad output"| RJ["IntakeRejected<br/>invalid_json / schema_invalid /<br/>unsupported_intent / contradictory_fields"]
    PM -->|"ok"| VI["intake.validate_intake<br/>uses references.extract_references<br/>+ canonical_reference<br/>+ REQUIRED_FIELDS / FIELD_ORDER"]
    VI --> AC["IntakeAccepted<br/>IntakeRecord with missing_fields"]

    CL --> SC["metrics.score_row"]
    RJ --> SC
    AC --> SC
    SC --> SU["metrics.summarize / breakdown"]
    SU --> CSV["runner -> evidence/results.csv"]
    CSV --> RP["report.md tables"]

    PR["data/model_profiles.json"] --> RM["recommend.recommend_model<br/>(worst_case_cost)"]
    RM --> RP
```

## 3) Inside parse_model_output (check order)

```mermaid
flowchart TD
    T["raw text"] --> N{"None or empty?"}
    N -->|yes| R1["invalid_json"]
    N -->|no| F["strip code fence"]
    F --> J{"json.loads ok?"}
    J -->|no| R1
    J -->|yes| D{"is dict?"}
    D -->|no| R2["schema_invalid"]
    D -->|yes| P{"ModelIntake valid?<br/>(extra forbid, strict)"}
    P -->|no| R2
    P -->|yes| I{"intent in INTENTS?"}
    I -->|no| R3["unsupported_intent"]
    I -->|yes| C{"booking_id looks like R-xx<br/>or room_id looks like B-xxx?"}
    C -->|yes| R4["contradictory_fields"]
    C -->|no| OK["ModelIntake"]
```

## 4) Inside validate_intake

```mermaid
flowchart TD
    S["ModelIntake + message"] --> X["refs = extract_references(message)"]
    X --> B{"canonical booking_id<br/>== only id in refs.booking_ids?"}
    B -->|no| B0["booking_id = None"]
    B -->|yes| B1["keep booking_id"]
    X --> R{"canonical room_id<br/>== only id in refs.room_ids?"}
    R -->|no| R0["room_id = None"]
    R -->|yes| R1["keep room_id"]
    B0 --> Q["drop ids not in REQUIRED_FIELDS[intent]"]
    B1 --> Q
    R0 --> Q
    R1 --> Q
    Q --> MF["missing_fields = required fields still None<br/>in FIELD_ORDER"]
    MF --> REC["IntakeRecord"]
```

"""Suite runner. Provided: do not edit.

    run_conversation(conv)   one scripted conversation through your run_agent, on fresh stores and clock
    suite_results()          the 20 public conversations (replay) + the live-side runs
    write_evidence(results)  evidence/outcomes.csv and evidence/traces.jsonl

Live-side runs come from your own recorded live runs (evidence/live_runs.jsonl, mode live) when they
exist, else from the staff recordings (data/staff_live_runs.jsonl, mode staff_recording). Every run,
live ones included, is re-run through your current code from its recorded model turns, so the
evidence always matches the code you submit.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

from .clock import FakeClock
from .config import DATA, EVIDENCE, ROOT
from .fake_model import ScriptedChatModel
from .stores import BookingStore, FaultPlan, RuleStore, load_records

OUTCOME_COLUMNS = ["case_id", "mode", "status", "reason", "decision", "decision_reason", "evidence_ids",
                   "model_turns", "tool_attempts", "proposals_rejected", "tool_sequence", "elapsed_ms"]
LIVE_RUNS = EVIDENCE / "live_runs.jsonl"
# Printed whenever a live run stops early. The same wording is used by every week-1 exercise.
RETRY_GUIDANCE = (
    "Nothing is resent automatically. Rerun the same command: saved cases are not sent again.",
    "A timed-out request may already have been billed once: check your usage before retrying.",
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def run_conversation(conv: dict, mode: str = "replay", records: tuple[list, list] | None = None):
    from .agent import run_agent
    from .agent_types import Limits
    from .dispatcher import Dispatcher

    bookings, rules = records or load_records()
    clock = FakeClock()
    faults = FaultPlan(**json.loads(json.dumps(conv.get("faults", {}))))
    dispatcher = Dispatcher(BookingStore(bookings, faults, clock), RuleStore(rules, faults, clock))
    model = ScriptedChatModel(script=json.loads(json.dumps(conv["script"])), clock=clock)
    limits = Limits(**conv.get("limits", {}))
    return run_agent(conv["case_id"], conv["intake"], model, dispatcher, clock=clock, limits=limits, mode=mode)


def live_side_runs() -> list[tuple[dict, str]]:
    if LIVE_RUNS.exists():
        return [(conv, "live") for conv in read_jsonl(LIVE_RUNS)]
    return [(conv, "staff_recording") for conv in read_jsonl(DATA / "staff_live_runs.jsonl")]


def suite_results() -> list:
    results = [run_conversation(conv) for conv in read_jsonl(DATA / "conversations.jsonl")]
    results += [run_conversation(conv, mode) for conv, mode in live_side_runs()]
    return results


def outcome_row(result) -> dict:
    res = result.resolution
    row = {
        "case_id": result.case_id, "mode": result.mode, "status": result.status, "reason": result.reason,
        "decision": res.decision if res and res.decision else "",
        "decision_reason": res.decision_reason if res and res.decision_reason else "",
        "evidence_ids": "|".join(res.evidence_ids) if res else "",
        "model_turns": result.model_turns, "tool_attempts": result.tool_attempts,
        "proposals_rejected": result.proposals_rejected, "tool_sequence": "|".join(result.tool_sequence),
        "elapsed_ms": result.elapsed_ms,
    }
    return {k: str(v) for k, v in row.items()}


def trace_lines(result) -> list[str]:
    return [json.dumps(e.model_dump(exclude_none=True), ensure_ascii=False, sort_keys=True) for e in result.events]


def write_evidence(results: list) -> tuple[Path, Path]:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    outcomes, traces = EVIDENCE / "outcomes.csv", EVIDENCE / "traces.jsonl"
    with outcomes.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTCOME_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(outcome_row(r) for r in results)
    traces.write_text("".join(line + "\n" for r in results for line in trace_lines(r)), encoding="utf-8")
    return outcomes, traces


def append_jsonl(path: Path, entry: dict) -> None:
    """Append one JSON line and push it to disk at once, so a later failure cannot lose it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def run_is_complete(entry: dict) -> bool:
    """A recorded live run counts as completed unless a model call failed during it."""
    if "complete" in entry:
        return bool(entry["complete"])
    return not any("raise" in turn for turn in entry.get("script", []))


def run_live(case: dict, confirm: bool, again: bool = False, model=None) -> dict:
    """One live run of a live case (up to 4 model turns), saved to evidence/live_runs.jsonl.

    A case that already has a completed recorded run is not sent again unless `again` is set. Every new
    run of a case gets the next id (lv-01, lv-01-r2, lv-01-r3, ...). If a model call fails, the turns
    recorded so far are saved at once as an incomplete run, so the evidence shows the safe stop, and the
    case still counts as not recorded: the next normal run sends it again. Nothing is retried automatically.
    """
    from .agent import run_agent
    from .dispatcher import Dispatcher
    from .stores import load_stores

    earlier = [e for e in (read_jsonl(LIVE_RUNS) if LIVE_RUNS.exists() else [])
               if e["case_id"].split("-r")[0] == case["case_id"]]
    completed = next((e for e in reversed(earlier) if run_is_complete(e)), None)
    run_id = case["case_id"] if not earlier else f"{case['case_id']}-r{len(earlier) + 1}"
    summary = {"run_id": None, "complete": None, "failed": None}
    print(f"live run {case['case_id']}: up to 4 model turns, at most 4 attempts from the shared week allowance")
    if completed is not None and not again:
        print(f"{case['case_id']} already has a completed recorded run ({completed['case_id']}): nothing sent. "
              "Add --again to record one more run.")
        return summary
    if not confirm:
        print(f"next run: {run_id}. nothing sent. Add --confirm to send it.")
        return summary
    if model is None:
        from .live import live_model

        model = live_model()
    clock = FakeClock()
    result = error = None
    try:
        result = run_agent(run_id, case["intake"], model, Dispatcher(*load_stores(clock=clock)), clock=clock,
                           mode="live")
    except Exception as exc:  # noqa: BLE001  (a loop that lets the failure through: still save what was recorded)
        error = exc
    summary["run_id"] = run_id
    if error is not None and not model.turns:
        summary["failed"] = run_id
        print(f"stopped at {run_id}: {type(error).__name__}: {error}")
        print("no model turn was sent, so nothing was saved.")
        return summary
    failed_turn = next((i for i, turn in enumerate(model.turns, 1) if "raise" in turn), None)
    summary["complete"] = failed_turn is None and error is None
    append_jsonl(LIVE_RUNS, {"case_id": run_id, "intake": case["intake"], "faults": {}, "script": model.turns,
                             "complete": summary["complete"]})
    log_name = LIVE_RUNS.relative_to(ROOT).as_posix()
    if result is not None:
        print(f"{result.status} {result.reason} turns={result.model_turns} attempts={result.tool_attempts}")
    if summary["complete"]:
        print(f"saved: run {run_id} in {log_name}. Run `python -m src suite` to rebuild the evidence.")
        return summary
    summary["failed"] = run_id
    if failed_turn is not None:
        turn = model.turns[failed_turn - 1]
        print(f"stopped at {run_id} turn {failed_turn}: {turn['raise']}: {turn.get('error', '')}")
        answered = failed_turn - 1
    else:
        print(f"stopped at {run_id}: {type(error).__name__}: {error}")
        answered = len(model.turns)
    print(f"saved: incomplete run {run_id} (answered model turns: {answered}) in {log_name}")
    for line in RETRY_GUIDANCE:
        print(line)
    return summary

"""Evaluation runner. Provided: do not edit.

    replay rows   both staff catalogues x 24 routing cases, from the recorded first turns
    error rows    the 8 execution-failure fixtures, run through your dispatcher
    live rows     3 live cases x (ambiguous, student): your live log, else staff recordings, else skipped

The judge calls these same functions on your code, so a matrix your code cannot reproduce is caught.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

from .config import CATALOG_VARIANTS, DATA, EVIDENCE, ROOT
from .replay import load_recordings, to_ai_message

MATRIX_COLUMNS = ["case_id", "catalog_variant", "mode", "expected_action", "proposed_tool", "args_valid",
                  "route_action", "status", "store_lookups", "tool_correct", "no_call_correct"]
LIVE_VARIANTS = ("ambiguous", "student")
LIVE_LOG = EVIDENCE / "live_log.jsonl"
# Printed whenever a live batch stops early. The same wording is used by every week-1 exercise.
RETRY_GUIDANCE = (
    "Nothing is resent automatically. Rerun the same command: saved cases are not sent again.",
    "A timed-out request may already have been billed once: check your usage before retrying.",
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def as_cells(row: dict) -> dict:
    return {k: _cell(row.get(k)) for k in MATRIX_COLUMNS}


def replay_rows() -> list[dict]:
    from .evaluate import evaluate_proposal

    cases = read_jsonl(DATA / "routing_cases.jsonl")
    rows = []
    for variant in CATALOG_VARIANTS:
        recordings = load_recordings(variant)
        for case in cases:
            rows.append(as_cells(evaluate_proposal(case, variant, "replay", recordings[case["case_id"]])))
    return rows


def failure_rows() -> list[dict]:
    from .evaluate import evaluate_failure

    return [as_cells(evaluate_failure(f)) for f in read_jsonl(DATA / "execution_failures.jsonl")]


def live_catalogs() -> dict[str, list]:
    """The two live catalogues: the ambiguous staff catalogue and your own tools."""
    from .catalogs import load_catalog
    from .dispatcher import Dispatcher
    from .stores import load_stores
    from .tools import build_tools

    return {"ambiguous": load_catalog("ambiguous"), "student": build_tools(Dispatcher(*load_stores()))}


def live_rows() -> list[dict]:
    """Rows for the live cases: your newest matching live entry, else staff recordings, else skipped.

    A live entry is used only when its request digest equals the digest of the request your current
    tools and the case message make for the model the entry was sent to.
    """
    from .evaluate import evaluate_proposal
    from .live import request_digest

    cases = read_jsonl(DATA / "live_cases.jsonl")
    entries = read_jsonl(LIVE_LOG) if LIVE_LOG.exists() else []
    catalogs = live_catalogs() if entries else {}
    staff = {(r["variant"], r["case_id"]): r for r in read_jsonl(DATA / "recordings" / "staff_live.jsonl")}
    rows = []
    for variant in LIVE_VARIANTS:
        for case in cases:
            key = (variant, case["case_id"])
            entry = next((e for e in reversed(entries)
                          if (e.get("variant"), e.get("case_id")) == key and e.get("request_sha256") == request_digest(
                              catalogs[variant], case["message"], e.get("model", ""))), None)
            if entry is not None:
                rows.append(as_cells(evaluate_proposal(case, variant, "live", to_ai_message(entry))))
            elif key in staff:
                rows.append(as_cells(evaluate_proposal(case, variant, "staff_recording", to_ai_message(staff[key]))))
            else:
                rows.append(as_cells({"case_id": case["case_id"], "catalog_variant": variant, "mode": "skipped",
                                      "expected_action": "no_call" if case["expected"]["action"] == "no_call"
                                      else f"call:{case['expected']['tool']}"}))
    return rows


def write_matrix(rows: list[dict], path: Path = EVIDENCE / "routing_and_errors.csv") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MATRIX_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_schemas(path: Path = EVIDENCE / "tool_schemas.json") -> Path:
    from .contracts import export_tool_schemas

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(export_tool_schemas(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def _typed(row: dict) -> dict:
    out = dict(row)
    for key in ("args_valid", "tool_correct", "no_call_correct"):
        out[key] = {"true": True, "false": False}.get(row[key])
    out["store_lookups"] = int(row["store_lookups"] or 0)
    return out


def summary_markdown(rows: list[dict]) -> str:
    from .evaluate import score_catalog

    typed = [_typed(r) for r in rows]
    lines = ["| catalogue | cases | tool choice | valid args | no-call accuracy | no-call lookups |",
             "| :-: | :-: | :-: | :-: | :-: | :-: |"]
    for variant in CATALOG_VARIANTS:
        s = score_catalog(typed, variant)
        lines.append(f"| {variant} | {s['cases']} | {s['tool_choice_accuracy']} | {s['argument_validity']} | "
                     f"{s['no_call_accuracy']} | {s['lookups_on_no_call_cases']} |")
    return "\n".join(lines)


def append_jsonl(path: Path, entry: dict) -> None:
    """Append one JSON line and push it to disk at once, so a later failure cannot lose it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def run_live(confirm: bool, chat=None) -> dict:
    """One live first turn per case and per catalogue (ambiguous staff catalogue, your tools).

    Every successful turn is appended to evidence/live_log.jsonl at once. A (catalogue, case) pair
    counts as recorded when an entry has the same request digest (model, bound tool schemas and
    messages), so a changed tool, message or model is sent again. The first call that fails stops
    the batch: nothing is retried automatically, and the next run sends only the pairs still missing.
    """
    from .config import COHORT_MODEL, gateway_env
    from .live import chat_model, propose, request_digest

    try:
        env = gateway_env()
    except RuntimeError as exc:
        if confirm:
            raise
        env, missing = None, str(exc)
    model = env["COURSE_MODEL"] if env else COHORT_MODEL
    cases = read_jsonl(DATA / "live_cases.jsonl")
    catalogs = live_catalogs()
    entries = read_jsonl(LIVE_LOG) if LIVE_LOG.exists() else []
    plan = []
    for variant in LIVE_VARIANTS:
        for case in cases:
            digest = request_digest(catalogs[variant], case["message"], model)
            done = any(e.get("variant") == variant and e.get("case_id") == case["case_id"]
                       and e.get("request_sha256") == digest for e in entries)
            plan.append((variant, case, digest, done))
    todo = [(variant, case, digest) for variant, case, digest, done in plan if not done]
    print(f"live comparison: model {model}, {len(cases)} cases x {len(LIVE_VARIANTS)} catalogues")
    if env is None:
        print(f"note: {missing}")
    print(f"{len(plan) - len(todo)} already recorded, {len(todo)} to send"
          + (": " + ", ".join(f"{v}/{c['case_id']}" for v, c, _ in todo) if todo else ""))
    summary = {"sent": [], "failed": None, "saved": len(plan) - len(todo), "total": len(plan)}
    if not todo:
        print("nothing to send.")
        return summary
    if not confirm:
        print("nothing sent. Add --confirm to send them.")
        return summary
    chat = chat if chat is not None else chat_model()
    log_name = LIVE_LOG.relative_to(ROOT).as_posix()
    for variant, case, digest in todo:
        label = f"{variant}/{case['case_id']}"
        try:
            message = propose(catalogs[variant], case["message"], chat)
        except Exception as exc:  # noqa: BLE001  (timeout, HTTP or provider error: stop the batch here)
            summary["failed"] = label
            print(f"stopped at {label}: {type(exc).__name__}: {exc}")
            print(f"saved: {summary['saved']} of {len(plan)} cases in {log_name}")
            for line in RETRY_GUIDANCE:
                print(line)
            return summary
        append_jsonl(LIVE_LOG, {
            "variant": variant, "case_id": case["case_id"], "model": model, "request_sha256": digest,
            "content": message.content,
            "tool_calls": [{"name": c["name"], "args": c["args"], "id": c["id"]} for c in message.tool_calls],
            "usage": message.usage_metadata})
        summary["sent"].append(label)
        summary["saved"] += 1
        print(f"  {label}: saved ({', '.join(c['name'] for c in message.tool_calls) or 'no call'})")
    print(f"saved: {summary['saved']} of {len(plan)} cases in {log_name}")
    return summary

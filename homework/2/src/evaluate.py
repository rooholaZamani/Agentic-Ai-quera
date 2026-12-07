"""Scoring the two catalogues on the routing cases, and the error rows."""

from __future__ import annotations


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


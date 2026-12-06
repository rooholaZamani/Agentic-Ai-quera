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
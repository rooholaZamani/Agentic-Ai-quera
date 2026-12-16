"""Dense search over one recipe's collection, with the course's eligibility rule. Provided: do not edit.

Dates are stored as integers YYYYMMDD (Chroma compares numbers only), and a version that is still
in force stores OPEN_END as its end date. A version is eligible on `as_of` when

    effective_from <= as_of < effective_until

and a question scoped to a room (for example R-17) may use that room's sources and campus-wide
sources, while a campus-wide question uses campus-wide sources only.
"""

from __future__ import annotations

from datetime import date

OPEN_END = 99991231


def date_number(iso: str) -> int:
    """"2026-11-01" -> 20261101 (the date must exist)."""
    day = date.fromisoformat(iso)
    return day.year * 10000 + day.month * 100 + day.day


def eligible_where(as_of: str, scope: str) -> dict:
    day = date_number(as_of)
    scopes = ["campus"] if scope == "campus" else ["campus", scope]
    return {"$and": [{"effective_from": {"$lte": day}}, {"effective_until": {"$gt": day}},
                     {"scope": {"$in": scopes}}]}


def search(store, recipe: str, query_vector: list[float], as_of: str | None = None, scope: str | None = None,
           k: int = 5):
    """Top-k hits of one recipe. Without as_of and scope every stored version can come back."""
    where = eligible_where(as_of, scope or "campus") if as_of else None
    return store.collection(recipe).query(query_vector, k, where=where)


def excerpt(hit) -> str:
    """How a citation renders: the stored original text and its canonical section ids."""
    meta = hit.metadata
    refs = ", ".join(f"{meta['doc_ref']}#{sid}" for sid in meta["section_ids"].split(","))
    return f"[{refs}] {hit.document}"

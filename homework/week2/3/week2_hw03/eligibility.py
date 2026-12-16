"""Which versions a question may use: the same rule for the dense filter and the sparse branch. Provided: do not edit."""

from __future__ import annotations

from datetime import date


def day_number(iso: str) -> int:
    day = date.fromisoformat(iso)
    return day.year * 10000 + day.month * 100 + day.day


def _scopes(scope: str) -> list[str]:
    return ["campus"] if scope == "campus" else ["campus", scope]


def eligible_where(as_of: str, scope: str) -> dict:
    day = day_number(as_of)
    return {"$and": [{"effective_from": {"$lte": day}}, {"effective_until": {"$gt": day}},
                     {"scope": {"$in": _scopes(scope)}}]}


def is_eligible(meta: dict, as_of: str, scope: str) -> bool:
    day = day_number(as_of)
    return meta["effective_from"] <= day < meta["effective_until"] and meta["scope"] in _scopes(scope)

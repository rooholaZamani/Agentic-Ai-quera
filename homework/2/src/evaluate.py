"""Scoring the two catalogues on the routing cases, and the error rows."""

from __future__ import annotations


def expected_action(expected: dict) -> str:
    # TODO: implement
    raise NotImplementedError


def args_valid(proposal: dict | None) -> bool | None:
    # TODO: implement
    raise NotImplementedError


def evaluate_proposal(case: dict, variant: str, mode: str, message, stores=None) -> dict:
    # TODO: implement
    raise NotImplementedError


def evaluate_failure(fixture: dict) -> dict:
    # TODO: implement
    raise NotImplementedError


def score_catalog(rows: list[dict], variant: str) -> dict:
    # TODO: implement
    raise NotImplementedError

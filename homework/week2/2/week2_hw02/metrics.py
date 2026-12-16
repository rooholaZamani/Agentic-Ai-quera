"""Section-level metrics, where each gold section appears or drops out, and the summary by slice.

TODO (step 4): implement the functions below.
"""

from __future__ import annotations

from .config import SLICES, STAGES, TOP_K  # noqa: F401  (you will need them)


def section_ranks(index, ranked_ids: list[str], required: list[dict]) -> dict[str, int | None]:
    raise NotImplementedError("section_ranks")


def recall_at_k(ranks: dict, k: int = TOP_K) -> float:
    raise NotImplementedError("recall_at_k")


def mrr_at_k(ranks: dict, k: int = TOP_K) -> float:
    raise NotImplementedError("mrr_at_k")


def packed_sections(index, packed: list[str], required: list[dict]) -> dict[str, bool]:
    raise NotImplementedError("packed_sections")


def gold_trace(index, run: dict, variant: str, required: list[dict]) -> list[dict]:
    raise NotImplementedError("gold_trace")


def summarize(index, runs: dict[str, dict], cases: list[dict]) -> list[dict]:
    raise NotImplementedError("summarize")

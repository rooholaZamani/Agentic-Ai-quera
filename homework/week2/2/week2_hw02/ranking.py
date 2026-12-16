"""Dense and sparse candidates, reciprocal rank fusion, reranking and one run per case.

TODO (steps 1 to 3): implement the five functions below.
"""

from __future__ import annotations

from .config import DEPTH, RRF_K, STAGES  # noqa: F401  (you will need them)
from .eligibility import eligible_where, is_eligible  # noqa: F401
from .packer import pack  # noqa: F401
from .sparse import BM25  # noqa: F401


def dense_ranked(index, question: str, as_of: str, scope: str, n: int = DEPTH) -> list[tuple[str, float]]:
    raise NotImplementedError("dense_ranked")


def sparse_ranked(index, question: str, as_of: str, scope: str, n: int = DEPTH) -> list[tuple[str, float]]:
    raise NotImplementedError("sparse_ranked")


def rrf(branches: list[list[str]], k: int = RRF_K, depth: int = DEPTH) -> list[tuple[str, float]]:
    raise NotImplementedError("rrf")


def rerank(index, question: str, fused_ids: list[str], top: int = DEPTH) -> list[tuple[str, float]]:
    raise NotImplementedError("rerank")


def run_case(index, case: dict, config: dict) -> dict:
    """{"stages": {stage: [chunk ids]}, "ranked": [chunk ids], "packed": [chunk ids]}"""
    raise NotImplementedError("run_case")

"""BM25 over the search view, with exact codes such as R-17 kept as one lexical unit.

TODO (step 2): implement sparse_tokens and the three methods of BM25.
"""

from __future__ import annotations

from collections.abc import Iterable

from .config import BM25_B, BM25_K1
from .normalize import normalize_search_text  # noqa: F401  (you will need it)


def sparse_tokens(text: str) -> list[str]:
    raise NotImplementedError("sparse_tokens")


class BM25:
    def __init__(self, texts: dict[str, str], k1: float = BM25_K1, b: float = BM25_B):
        """texts maps a chunk id to its search text. Statistics cover every text given here."""
        raise NotImplementedError("BM25.__init__")

    def score(self, query: str, chunk_id: str) -> float:
        raise NotImplementedError("BM25.score")

    def rank(self, query: str, candidate_ids: Iterable[str], n: int) -> list[tuple[str, float]]:
        raise NotImplementedError("BM25.rank")

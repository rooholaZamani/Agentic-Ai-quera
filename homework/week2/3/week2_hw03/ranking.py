"""The completed retriever: dense and BM25 candidates with one eligibility rule, fused with RRF. Provided: do not edit."""

from __future__ import annotations

from .config import DEPTH, RRF_K
from .eligibility import eligible_where, is_eligible
from .sparse import BM25

_BM25: dict[int, BM25] = {}


def bm25_for(index) -> BM25:
    if id(index) not in _BM25:
        _BM25[id(index)] = BM25(index.search_texts)
    return _BM25[id(index)]


def dense_ranked(index, question: str, as_of: str, scope: str, n: int = DEPTH) -> list[tuple[str, float]]:
    hits = index.collection.query(index.query_vector(question), n, where=eligible_where(as_of, scope))
    return [(h.id, h.score) for h in hits]


def sparse_ranked(index, question: str, as_of: str, scope: str, n: int = DEPTH) -> list[tuple[str, float]]:
    candidates = [cid for cid in index.ids if is_eligible(index.metas[cid], as_of, scope)]
    return bm25_for(index).rank(question, candidates, n)


def rrf(branches: list[list[str]], k: int = RRF_K, depth: int = DEPTH) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for branch in branches:
        for rank, cid in enumerate(branch[:depth], 1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    fused = [(cid, round(score, 9)) for cid, score in scores.items()]
    fused.sort(key=lambda item: (-item[1], item[0]))
    return fused


def retrieve(index, question: str, as_of: str, scope: str) -> dict:
    """Candidates for one scoped question: both branches (DEPTH each) and the fused list (DEPTH)."""
    dense = [cid for cid, _ in dense_ranked(index, question, as_of, scope, DEPTH)]
    sparse = [cid for cid, _ in sparse_ranked(index, question, as_of, scope, DEPTH)]
    fused = [cid for cid, _ in rrf([dense, sparse], RRF_K, DEPTH)][:DEPTH]
    return {"dense": dense, "bm25": sparse, "candidates": fused}

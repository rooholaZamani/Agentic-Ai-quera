"""BM25 over the search view, with exact codes such as R-17 kept as one lexical unit. Provided: do not edit."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable

from .config import BM25_B, BM25_K1
from .normalize import normalize_search_text

_TOKEN = re.compile(r"[a-z]-[0-9]+|\w+")


def sparse_tokens(text: str) -> list[str]:
    return _TOKEN.findall(normalize_search_text(text))


class BM25:
    def __init__(self, texts: dict[str, str], k1: float = BM25_K1, b: float = BM25_B):
        self.k1, self.b = k1, b
        self.tf = {cid: Counter(sparse_tokens(t)) for cid, t in texts.items()}
        self.length = {cid: sum(c.values()) for cid, c in self.tf.items()}
        self.n = len(self.tf)
        self.avgdl = sum(self.length.values()) / self.n if self.n else 0.0
        df = Counter()
        for counts in self.tf.values():
            df.update(counts.keys())
        self.idf = {t: math.log(1 + (self.n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def score(self, query: str, chunk_id: str) -> float:
        counts, length, total = self.tf[chunk_id], self.length[chunk_id], 0.0
        for term in dict.fromkeys(sparse_tokens(query)):
            f = counts.get(term, 0)
            if f:
                norm = self.k1 * (1 - self.b + self.b * length / self.avgdl)
                total += self.idf[term] * f * (self.k1 + 1) / (f + norm)
        return round(total, 6)

    def rank(self, query: str, candidate_ids: Iterable[str], n: int) -> list[tuple[str, float]]:
        scored = [(cid, self.score(query, cid)) for cid in candidate_ids]
        scored = [item for item in scored if item[1] > 0]
        scored.sort(key=lambda item: (-item[1], item[0]))
        return scored[:n]

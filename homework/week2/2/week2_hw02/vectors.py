"""Model-free adapters over staff-computed vectors and reranker scores. Provided: do not edit.

The vectors were computed once by the course staff with intfloat/multilingual-e5-small, using its
"query: " and "passage: " prefixes (see the fixture manifest for the model revision and library
versions). This adapter looks a text up by the hash of the exact model input. A text that is not in
the fixture raises EmbeddingCacheMiss: the fixture only covers the expected inputs listed next to
it, so a miss usually means a chunk boundary or a normalization step differs from the expected one.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


class EmbeddingCacheMiss(KeyError):
    def __init__(self, kind: str, text: str):
        super().__init__(f"no staff vector for this {kind}: {text[:80]!r}")
        self.kind = kind
        self.text = text


def input_key(model: str, kind: str, text: str) -> str:
    """kind is "query" or "passage"; text is the normalized text (without the prefix)."""
    return hashlib.sha256(f"{model}\n{kind}: {text}".encode("utf-8")).hexdigest()


class EmbeddingFixture:
    def __init__(self, path: str | Path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.model = data["model"]
        self.revision = data["revision"]
        self.dim = data["dim"]
        self._vectors: dict[str, list[float]] = data["vectors"]

    def add(self, other: "EmbeddingFixture") -> None:
        self._vectors.update(other._vectors)

    def has(self, kind: str, text: str) -> bool:
        return input_key(self.model, kind, text) in self._vectors

    def _get(self, kind: str, text: str) -> list[float]:
        vector = self._vectors.get(input_key(self.model, kind, text))
        if vector is None:
            raise EmbeddingCacheMiss(kind, text)
        return list(vector)

    def embed_query(self, text: str) -> list[float]:
        return self._get("query", text)

    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        return [self._get("passage", t) for t in texts]


class RerankCacheMiss(KeyError):
    def __init__(self, query: str, passage: str):
        super().__init__(f"no staff reranker score for this pair: {query[:40]!r} / {passage[:40]!r}")


def pair_key(model: str, query: str, passage: str) -> str:
    """query and passage are normalized texts (the search view)."""
    return hashlib.sha256(f"{model}\n{query}\n{passage}".encode("utf-8")).hexdigest()


class RerankFixture:
    """Cross-encoder scores computed once by the staff with BAAI/bge-reranker-v2-m3 (raw logits)."""

    def __init__(self, path: str | Path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.model = data["model"]
        self.revision = data["revision"]
        self._scores: dict[str, float] = data["scores"]

    def add(self, other: "RerankFixture") -> None:
        self._scores.update(other._scores)

    def score(self, query: str, passage: str) -> float:
        value = self._scores.get(pair_key(self.model, query, passage))
        if value is None:
            raise RerankCacheMiss(query, passage)
        return value

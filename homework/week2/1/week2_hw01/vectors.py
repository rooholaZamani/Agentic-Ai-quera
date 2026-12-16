"""Model-free embedding adapter over staff-computed vectors. Provided: do not edit.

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

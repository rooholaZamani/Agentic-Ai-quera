"""The course's Chroma setup, behind one narrow interface. Provided: do not edit.

    store = VectorStore("index", backend="auto")
    col = store.collection("heading_aware")          # get or create, cosine space
    col.upsert(ids, embeddings, documents, metadatas)
    col.get(ids=None, where=None) -> {"ids", "documents", "metadatas", "embeddings"}
    col.delete(ids=None, where=None)
    col.query(embedding, n_results, where=None) -> [Hit(id, score, document, metadata)]
    col.count()

Two backends with the same behaviour:

    chroma  a real chromadb.PersistentClient at `path` (install requirements-chroma.txt)
    local   an in-process store persisted as JSON files at `path` (no extra packages)

backend="auto" uses chroma when the package is installed and local otherwise. The Quera judge runs
the local backend. Your code must only use this interface, so it behaves the same on both.

`where` uses Chroma's syntax and rules: exactly one key per dict, {"field": value} or
{"field": {"$eq"|"$ne"|"$in"|"$nin"|"$gt"|"$gte"|"$lt"|"$lte": v}}, and {"$and": [...]} or
{"$or": [...]} with at least two parts. $gt/$gte/$lt/$lte only take an int or float (Chroma rejects
a string such as "2026-11-01"), and $in/$nin take a non-empty list. Metadata values are str, int,
float or bool (no None, no lists). A query returns hits sorted by cosine similarity (high first)
and, on a tie, by id; the score is 1 - cosine distance.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Hit:
    id: str
    score: float
    document: str
    metadata: dict


_RANGE = ("$gt", "$gte", "$lt", "$lte")
_OPERATORS = ("$eq", "$ne", "$in", "$nin") + _RANGE


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _same(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if _number(a) and _number(b):
        return a == b
    return type(a) is type(b) and a == b


def check_where(where: dict) -> None:
    """Reject a filter the way Chroma 1.5 does, so both backends accept exactly the same filters."""
    if not isinstance(where, dict) or len(where) != 1:
        raise ValueError(f"Expected where to have exactly one operator, got {where}")
    key, cond = next(iter(where.items()))
    if key in ("$and", "$or"):
        if not isinstance(cond, list) or len(cond) < 2:
            raise ValueError(f"Expected where value for $and or $or to be a list with at least two where expressions, got {cond}")
        for part in cond:
            check_where(part)
        return
    if key.startswith("$"):
        raise ValueError(f"unsupported where operator {key}")
    ops = cond if isinstance(cond, dict) else {"$eq": cond}
    if len(ops) != 1:
        raise ValueError(f"Expected operator expression to have exactly one operator, got {cond}")
    op, ref = next(iter(ops.items()))
    if op not in _OPERATORS:
        raise ValueError(f"unsupported where operator {op}")
    if op in _RANGE and not _number(ref):
        raise ValueError(f"Expected operand value to be an int or a float for operator {op}, got {ref}")
    if op in ("$in", "$nin") and (not isinstance(ref, list) or not ref or len({type(x) for x in ref}) != 1):
        raise ValueError(f"Expected where operand value to be a non-empty list, and all values to be of the same type got {ref}")
    if op in ("$eq", "$ne") and not isinstance(ref, (str, int, float, bool)):
        raise ValueError(f"Expected where operand value to be a str, int, float or bool, got {ref}")


def _match(meta: dict, where: dict | None) -> bool:
    if not where:
        return True
    key, cond = next(iter(where.items()))
    if key == "$and":
        return all(_match(meta, c) for c in cond)
    if key == "$or":
        return any(_match(meta, c) for c in cond)
    op, ref = next(iter((cond if isinstance(cond, dict) else {"$eq": cond}).items()))
    present, value = key in meta, meta.get(key)
    if op == "$eq":
        return present and _same(value, ref)
    if op == "$ne":
        return not (present and _same(value, ref))
    if op == "$in":
        return present and any(_same(value, r) for r in ref)
    if op == "$nin":
        return not (present and any(_same(value, r) for r in ref))
    if not present or not _number(value):
        return False
    return {"$gt": value > ref, "$gte": value >= ref, "$lt": value < ref, "$lte": value <= ref}[op]


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def _check_metadata(metadatas: list[dict]) -> None:
    for meta in metadatas:
        for key, value in meta.items():
            if not isinstance(value, (str, int, float, bool)) or value is None:
                raise ValueError(f"metadata {key!r} must be str, int, float or bool, got {type(value).__name__}")


class _LocalCollection:
    def __init__(self, path: Path, name: str):
        self.name = name
        self._file = path / f"{name}.json"
        self._rows: dict[str, dict] = {}
        self._load()
        if not self._file.exists():
            self._save()

    def _load(self) -> None:
        # Re-read on every call, like a persistent client: two handles never disagree.
        self._rows = json.loads(self._file.read_text(encoding="utf-8")) if self._file.exists() else {}

    def _save(self) -> None:
        self._file.parent.mkdir(parents=True, exist_ok=True)
        self._file.write_text(json.dumps(self._rows, ensure_ascii=False, sort_keys=True), encoding="utf-8")

    def count(self) -> int:
        self._load()
        return len(self._rows)

    def upsert(self, ids, embeddings, documents, metadatas) -> None:
        if not (len(ids) == len(embeddings) == len(documents) == len(metadatas)):
            raise ValueError("ids, embeddings, documents and metadatas must have the same length")
        _check_metadata(metadatas)
        self._load()
        for i, e, d, m in zip(ids, embeddings, documents, metadatas):
            self._rows[i] = {"embedding": [float(x) for x in e], "document": d, "metadata": dict(m)}
        self._save()

    def get(self, ids=None, where=None) -> dict:
        if where:
            check_where(where)
        self._load()
        keys = sorted(self._rows) if ids is None else [i for i in ids if i in self._rows]
        keys = [k for k in keys if _match(self._rows[k]["metadata"], where)]
        return {"ids": keys, "documents": [self._rows[k]["document"] for k in keys],
                "metadatas": [dict(self._rows[k]["metadata"]) for k in keys],
                "embeddings": [list(self._rows[k]["embedding"]) for k in keys]}

    def delete(self, ids=None, where=None) -> None:
        doomed = self.get(ids=ids, where=where)["ids"]
        for key in doomed:
            del self._rows[key]
        self._save()

    def query(self, embedding, n_results: int, where=None) -> list[Hit]:
        found = self.get(where=where)
        hits = [Hit(i, round(_cosine(embedding, e), 6), d, m)
                for i, e, d, m in zip(found["ids"], found["embeddings"], found["documents"], found["metadatas"])]
        hits.sort(key=lambda h: (-h.score, h.id))
        return hits[:n_results]


class _ChromaCollection:
    def __init__(self, collection):
        self._c = collection
        self.name = collection.name

    def count(self) -> int:
        return self._c.count()

    def upsert(self, ids, embeddings, documents, metadatas) -> None:
        _check_metadata(metadatas)
        if ids:
            self._c.upsert(ids=list(ids), embeddings=[list(map(float, e)) for e in embeddings],
                           documents=list(documents), metadatas=[dict(m) for m in metadatas])

    def get(self, ids=None, where=None) -> dict:
        if where:
            check_where(where)
        got = self._c.get(ids=list(ids) if ids is not None else None, where=where or None,
                          include=["documents", "metadatas", "embeddings"])
        order = sorted(range(len(got["ids"])), key=lambda k: got["ids"][k])
        return {"ids": [got["ids"][k] for k in order], "documents": [got["documents"][k] for k in order],
                "metadatas": [dict(got["metadatas"][k]) for k in order],
                "embeddings": [list(map(float, got["embeddings"][k])) for k in order]}

    def delete(self, ids=None, where=None) -> None:
        doomed = self.get(ids=ids, where=where)["ids"]
        if doomed:
            self._c.delete(ids=doomed)

    def query(self, embedding, n_results: int, where=None) -> list[Hit]:
        # Exact on purpose: ask for every candidate that passes the filter, then sort like the local backend.
        total = len(self.get(where=where)["ids"])
        if total == 0:
            return []
        got = self._c.query(query_embeddings=[list(map(float, embedding))], n_results=total, where=where or None,
                            include=["documents", "metadatas", "distances"])
        hits = [Hit(i, round(1.0 - float(dist), 6), d, dict(m))
                for i, dist, d, m in zip(got["ids"][0], got["distances"][0], got["documents"][0], got["metadatas"][0])]
        hits.sort(key=lambda h: (-h.score, h.id))
        return hits[:n_results]


class VectorStore:
    def __init__(self, path: str | Path, backend: str = "auto"):
        self.path = Path(path)
        if backend == "auto":
            try:
                import chromadb  # noqa: F401
                backend = "chroma"
            except ImportError:
                backend = "local"
        if backend not in ("chroma", "local"):
            raise ValueError("backend must be auto, chroma or local")
        self.backend = backend
        if backend == "chroma":
            import chromadb

            self._client = chromadb.PersistentClient(path=str(self.path))

    def collection(self, name: str):
        if self.backend == "chroma":
            return _ChromaCollection(self._client.get_or_create_collection(name, configuration={"hnsw": {"space": "cosine"}}))
        return _LocalCollection(self.path, name)

    def delete_collection(self, name: str) -> None:
        if self.backend == "chroma":
            if name in self.list_collections():
                self._client.delete_collection(name)
        else:
            (self.path / f"{name}.json").unlink(missing_ok=True)

    def list_collections(self) -> list[str]:
        if self.backend == "chroma":
            return sorted(c if isinstance(c, str) else c.name for c in self._client.list_collections())
        return sorted(p.stem for p in self.path.glob("*.json")) if self.path.exists() else []

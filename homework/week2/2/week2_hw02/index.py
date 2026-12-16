"""The ready heading-aware index and its fixtures, behind one object. Provided: do not edit.

    index = Index()                       # loads data/, builds the store collection if it is empty
    index.collection                      # the "heading_aware" collection (VectorStore interface)
    index.metas[chunk_id]                 # metadata of a chunk (doc_ref, scope, dates, start, end, ...)
    index.texts[chunk_id]                 # original text of a chunk
    index.search_texts[chunk_id]          # its search view (BM25 runs on this)
    index.query_vector(question)          # staff e5 vector of the normalized question
    index.rerank_score(question, chunk_id)
    index.evidence_span(section_ref, evidence) -> (doc_ref, start, end)
    index.contains(chunk_id, span) -> bool
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from .corpus import load_corpus
from .normalize import normalize_search_text
from .store import VectorStore
from .vectors import EmbeddingFixture, RerankFixture

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class Index:
    def __init__(self, store_path: str | Path | None = None, backend: str = "local", data: Path = DATA):
        self.data = Path(data)
        records = [json.loads(line) for line in (self.data / "index" / "heading_aware.jsonl").read_text(
            encoding="utf-8").splitlines() if line.strip()]
        self.ids = [r["id"] for r in records]
        self.metas = {r["id"]: r["metadata"] for r in records}
        self.texts = {r["id"]: r["document"] for r in records}
        self.search_texts = {i: m["search_text"] for i, m in self.metas.items()}
        self.docs = {d.ref: d for d in load_corpus(self.data / "corpus")}
        self.embedder = EmbeddingFixture(self.data / "fixtures" / "e5_vectors.json")
        self.reranker = RerankFixture(self.data / "fixtures" / "rerank_scores.json")
        self.store = VectorStore(store_path or tempfile.mkdtemp(prefix="hw02-index-"), backend)
        self.collection = self.store.collection("heading_aware")
        if sorted(self.collection.get()["ids"]) != sorted(self.ids):
            self.store.delete_collection("heading_aware")
            self.collection = self.store.collection("heading_aware")
            vectors = self.embedder.embed_passages([self.search_texts[i] for i in self.ids])
            self.collection.upsert(self.ids, vectors, [self.texts[i] for i in self.ids],
                                   [self.metas[i] for i in self.ids])

    def query_vector(self, question: str) -> list[float]:
        return self.embedder.embed_query(normalize_search_text(question))

    def rerank_score(self, question: str, chunk_id: str) -> float:
        return self.reranker.score(normalize_search_text(question), self.search_texts[chunk_id])

    def section_of(self, chunk_id: str) -> str:
        meta = self.metas[chunk_id]
        return f"{meta['doc_ref']}#{meta['section_ids'].split(',')[0]}"

    def evidence_span(self, section_ref: str, evidence: str) -> tuple[str, int, int]:
        """Source offsets of a labelled evidence quote: its first occurrence inside the section."""
        doc_ref, section_id = section_ref.split("#")
        doc = self.docs[doc_ref]
        sec = next(s for s in doc.sections if s.section_id == section_id)
        start = doc.text.find(evidence, sec.start, sec.end)
        if start < 0:
            raise ValueError(f"evidence not found in {section_ref}")
        return doc_ref, start, start + len(evidence)

    def contains(self, chunk_id: str, span: tuple[str, int, int]) -> bool:
        meta = self.metas[chunk_id]
        doc_ref, start, end = span
        return meta["doc_ref"] == doc_ref and meta["start"] <= start and end <= meta["end"]

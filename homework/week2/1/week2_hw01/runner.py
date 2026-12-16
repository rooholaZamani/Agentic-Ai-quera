"""Paths, the build and update commands, and the evidence files. Provided: do not edit."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from .chunking import OVERLAP, RECIPES, SIZE, chunk_document
from .corpus import load_corpus
from .store import VectorStore
from .tokenizer import TOKENIZER_VERSION
from .vectors import EmbeddingFixture

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CORPUS = DATA / "corpus"
FIXTURES = DATA / "fixtures"
EVIDENCE = ROOT / "evidence"
STORE = ROOT / "index_store"


def embedder() -> EmbeddingFixture:
    return EmbeddingFixture(FIXTURES / "e5_vectors.json")


def base_docs():
    return load_corpus(CORPUS, "manifest.json")


def update_docs():
    return load_corpus(CORPUS, "updates_manifest.json")


def probes() -> list[dict]:
    return json.loads((DATA / "probes.json").read_text(encoding="utf-8"))


def open_store(path: Path | str = STORE, backend: str = "auto", fresh: bool = False) -> VectorStore:
    store = VectorStore(path, backend)
    if fresh:
        for name in store.list_collections():
            store.delete_collection(name)
    return store


def build(store: VectorStore, updates: bool = False) -> list[dict]:
    from . import indexer

    report = indexer.import_documents(store, base_docs(), embedder())
    if updates:
        report += indexer.import_documents(store, update_docs(), embedder())
    return report


def index_manifest(store: VectorStore) -> dict:
    fixture = embedder()
    docs = base_docs()
    recipes = {}
    for recipe in RECIPES:
        metas = store.collection(recipe).get()["metadatas"]
        recipes[recipe] = {"size": SIZE, "overlap": OVERLAP, "chunks": len(metas),
                           "documents": len({m["doc_id"] for m in metas}),
                           "versions": len({m["doc_ref"] for m in metas})}
    return {
        "corpus": {"manifest_sha256": hashlib.sha256((CORPUS / "manifest.json").read_bytes()).hexdigest(),
                   "documents": len({d.doc_id for d in docs}), "versions": len(docs),
                   "sections": sum(len(d.sections) for d in docs)},
        "embedding": {"model": fixture.model, "revision": fixture.revision, "dim": fixture.dim},
        "fixture_manifest_sha256": hashlib.sha256((FIXTURES / "fixture_manifest.json").read_bytes()).hexdigest(),
        "tokenizer": TOKENIZER_VERSION,
        "recipes": recipes,
    }


def evidence(backend: str = "local") -> tuple[dict, list[dict]]:
    """Build the base corpus into a fresh temporary store and compare the recipes on the probes."""
    from . import probes as probes_mod

    tmp = Path(tempfile.mkdtemp(prefix="hw01-evidence-"))
    try:
        store = open_store(tmp, backend)
        build(store)
        rows = probes_mod.compare_recipes(store, embedder(), probes(), base_docs())
        manifest = index_manifest(store)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return manifest, rows


def write_evidence(manifest: dict, rows: list[dict]) -> None:
    from .probes import COMPARISON_COLUMNS

    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "index_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
                                                  + "\n", encoding="utf-8")
    with (EVIDENCE / "chunk_comparison.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COMPARISON_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def input_differences() -> list[str]:
    """Chunk texts that the staff vectors do not cover (each one would be an EmbeddingCacheMiss)."""
    expected = json.loads((FIXTURES / "expected_inputs.json").read_text(encoding="utf-8"))
    problems = []
    for group, docs in (("corpus", base_docs()), ("updates", update_docs())):
        for recipe in RECIPES:
            want = [(e["doc"], e["search_text"]) for e in expected["recipes"][recipe][group]]
            got = [(d.ref, c.search_text) for d in docs for c in chunk_document(d, recipe)]
            for doc_ref, text in got:
                if (doc_ref, text) not in want:
                    problems.append(f"{recipe} {doc_ref}: unexpected chunk text {text[:60]!r}")
            for doc_ref, text in want:
                if (doc_ref, text) not in got:
                    problems.append(f"{recipe} {doc_ref}: missing chunk text {text[:60]!r}")
    return problems

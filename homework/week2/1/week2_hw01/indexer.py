"""Chunk metadata, its validation, and a repeatable import into one collection per recipe.

TODO (step 3): implement chunk_metadata, validate_metadata and import_documents.
REQUIRED_METADATA and MetadataError are fixed: the judge reads your collections through them.
"""

from __future__ import annotations

from .chunking import RECIPES, chunk_document  # noqa: F401  (you will need them)
from .retrieval import OPEN_END, date_number  # noqa: F401  (you will need them)

REQUIRED_METADATA = {
    "recipe": str, "doc_id": str, "version": str, "doc_ref": str, "title": str, "scope": str,
    "effective_from": int, "effective_until": int, "source_path": str,
    "start": int, "end": int, "token_count": int,
    "section_ids": str, "spans": str, "search_text": str, "content_sha256": str,
}


class MetadataError(ValueError):
    """Chunk metadata that must not reach the store."""


def chunk_metadata(doc, chunk) -> dict:
    """The metadata stored next to one chunk (see the table in the statement)."""
    raise NotImplementedError("chunk_metadata")


def validate_metadata(meta: dict) -> None:
    """Raise MetadataError when a field is missing, has the wrong type, or is inconsistent."""
    raise NotImplementedError("validate_metadata")


def import_documents(store, docs, embedder, recipes=RECIPES) -> list[dict]:
    """Import every document into every recipe's collection.

    Returns one row per (recipe, document) in that order:
    {"recipe", "doc", "status", "added", "updated", "removed", "kept"}
    where status is "new", "new_version", "corrected" or "unchanged".
    """
    raise NotImplementedError("import_documents")

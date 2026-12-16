"""Two chunking recipes with full provenance: fixed windows and heading-aware chunks.

TODO (step 2): implement fixed_windows and heading_aware_chunks. Chunk, the constants and
chunk_document are fixed: the rest of the project and the judge rely on them.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .corpus import Document
from .normalize import normalize_search_text  # noqa: F401  (you will need it)
from .tokenizer import tokenize  # noqa: F401  (you will need it)

SIZE, OVERLAP = 192, 32
RECIPES = ("fixed_window", "heading_aware")


@dataclass
class Chunk:
    chunk_id: str          # fw:CP-GUEST@2:208-1053  or  ha:CP-GUEST@2#after-hours:640-905
    recipe: str            # "fixed_window" or "heading_aware"
    doc_id: str
    version: str
    start: int             # offsets into the full document text, end exclusive
    end: int
    text: str              # the original text, exactly document.text[start:end]
    search_text: str       # normalize_search_text(text)
    token_count: int
    section_ids: list[str] = field(default_factory=list)   # sections the chunk overlaps, in source order
    spans: list[dict] = field(default_factory=list)        # [{"section_id", "start", "end"}] per overlapped section


def fixed_windows(doc: Document, size: int = SIZE, overlap: int = OVERLAP) -> list[Chunk]:
    raise NotImplementedError("fixed_windows")


def heading_aware_chunks(doc: Document, size: int = SIZE, overlap: int = OVERLAP) -> list[Chunk]:
    raise NotImplementedError("heading_aware_chunks")


def chunk_document(doc: Document, recipe: str) -> list[Chunk]:
    if recipe == "fixed_window":
        return fixed_windows(doc)
    if recipe == "heading_aware":
        return heading_aware_chunks(doc)
    raise ValueError(f"unknown recipe {recipe!r}")

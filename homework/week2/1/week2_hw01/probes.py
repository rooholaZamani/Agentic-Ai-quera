"""Dense retrieval on the development probes, once per recipe, and what each recipe did to the evidence.

TODO (step 4): implement compare_recipes. COMPARISON_COLUMNS and TOP_K are fixed.
"""

from __future__ import annotations

from .chunking import RECIPES  # noqa: F401  (you will need it)
from .normalize import normalize_search_text  # noqa: F401
from .retrieval import search  # noqa: F401
from .tokenizer import tokenize  # noqa: F401

COMPARISON_COLUMNS = ["case_id", "recipe", "retrieved_chunk_ids", "retrieved_sections", "required_sections",
                      "matched_sections", "coverage", "evidence_split", "duplicate_tokens", "observations"]
TOP_K = 5


def compare_recipes(store, embedder, probes: list[dict], docs) -> list[dict]:
    """One row per probe and recipe (probe order, then fixed_window before heading_aware), with the
    columns of COMPARISON_COLUMNS as strings."""
    raise NotImplementedError("compare_recipes")

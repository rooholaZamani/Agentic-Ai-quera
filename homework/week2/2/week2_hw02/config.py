"""Fixed retrieval settings shared by every variant. Provided: do not edit."""

from __future__ import annotations

TOP_K = 5                 # metrics look at the first 5 unique sections
DEPTH = 12                # candidates per branch, fused candidates, reranked candidates
RRF_K = 60                # baseline fusion constant
BM25_K1, BM25_B = 1.2, 0.75
PACK_MAX_EXCERPTS, PACK_MAX_TOKENS = 4, 1600
VARIANTS = ("dense", "bm25", "hybrid", "hybrid_reranked")
SLICES = ("exact_room_code", "persian_paraphrase", "date_version_conflict", "paired_source", "unanswerable")

# Stages each variant goes through, in order. "final" is the variant's ranked list cut to TOP_K
# unique sections; "packed" is what the supplied packer keeps from the variant's ranked list.
STAGES = {
    "dense": ("dense", "final", "packed"),
    "bm25": ("bm25", "final", "packed"),
    "hybrid": ("dense", "bm25", "fused", "final", "packed"),
    "hybrid_reranked": ("dense", "bm25", "fused", "reranked", "final", "packed"),
}


def config_id(variant: str, rrf_k: int = RRF_K) -> str:
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    if variant in ("dense", "bm25") or rrf_k == RRF_K:
        return variant
    return f"{variant}-k{rrf_k}"


def make_config(variant: str, rrf_k: int = RRF_K) -> dict:
    return {"config_id": config_id(variant, rrf_k), "variant": variant, "rrf_k": rrf_k, "depth": DEPTH}

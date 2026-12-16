"""The supplied context packer, the same for every variant. Provided: do not edit.

Walks a ranked list and keeps at most 4 excerpts and 1,600 tokens, counting each excerpt as
"[chunk_id]" on one line and its original text below. A text already packed is skipped, and a
candidate that does not fit is skipped while the next ones are still considered.
"""

from __future__ import annotations

from .config import PACK_MAX_EXCERPTS, PACK_MAX_TOKENS
from .tokenizer import count_tokens


def excerpt_tokens(chunk_id: str, text: str) -> int:
    return count_tokens(f"[{chunk_id}]\n{text}")


def pack(ranked_ids: list[str], texts: dict[str, str], max_excerpts: int = PACK_MAX_EXCERPTS,
         max_tokens: int = PACK_MAX_TOKENS) -> list[str]:
    packed, seen, used = [], set(), 0
    for chunk_id in ranked_ids:
        if len(packed) == max_excerpts:
            break
        text = texts[chunk_id]
        if text in seen:
            continue
        cost = excerpt_tokens(chunk_id, text)
        if used + cost > max_tokens:
            continue
        packed.append(chunk_id)
        seen.add(text)
        used += cost
    return packed

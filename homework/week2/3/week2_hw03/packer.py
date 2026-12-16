"""The evidence packet: at most 4 excerpts and 1,600 tokens, in rank order, never clipped.

TODO (step 1): implement pack.

Candidate, Excerpt, Packet, excerpt_header, candidates_from_index and Packet.render are fixed: the answer
step, the runner and the judge rely on them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .config import PACK_MAX_EXCERPTS, PACK_MAX_TOKENS
from .tokenizer import count_tokens

OPEN_END = 99991231


@dataclass(frozen=True)
class Candidate:
    chunk_id: str              # stable id, used as the excerpt id
    section_ref: str           # doc_id@version#section_id
    text: str                  # original text
    effective_from: int        # YYYYMMDD
    effective_until: int       # YYYYMMDD or OPEN_END


@dataclass(frozen=True)
class Excerpt:
    excerpt_id: str
    section_ref: str
    header: str
    text: str
    tokens: int                # count_tokens(header + "\n" + text)


@dataclass
class Packet:
    excerpts: list[Excerpt] = field(default_factory=list)
    dropped: list[dict] = field(default_factory=list)       # [{"chunk_id", "reason"}] in candidate order
    tokens: int = 0                                         # sum of the excerpts' tokens

    def ids(self) -> list[str]:
        return [e.excerpt_id for e in self.excerpts]

    def render(self) -> str:
        return "\n\n".join(f"{e.header}\n{e.text}" for e in self.excerpts)


def _iso(day: int) -> str:
    return "open" if day == OPEN_END else date(day // 10000, day // 100 % 100, day % 100).isoformat()


def excerpt_header(c: Candidate) -> str:
    return f"[{c.chunk_id}] {c.section_ref} | {_iso(c.effective_from)}..{_iso(c.effective_until)}"


def excerpt_tokens(c: Candidate) -> int:
    return count_tokens(f"{excerpt_header(c)}\n{c.text}")


def candidates_from_index(index, chunk_ids: list[str]) -> list[Candidate]:
    out = []
    for cid in chunk_ids:
        meta = index.metas[cid]
        out.append(Candidate(cid, index.section_of(cid), index.texts[cid], meta["effective_from"], meta["effective_until"]))
    return out


def pack(candidates: list[Candidate], max_excerpts: int = PACK_MAX_EXCERPTS, max_tokens: int = PACK_MAX_TOKENS) -> Packet:
    """TODO (step 1): build the packet from candidates in rank order (see the statement for the rules)."""
    raise NotImplementedError("pack")

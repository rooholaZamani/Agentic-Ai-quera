"""The pinned course tokenizer. Provided: do not edit.

    tokenize(text) -> [Token(text, start, end)]     offsets index into `text`, end exclusive
    count_tokens(text) -> int

A token is a run of letters, digits, underscore and ZWNJ (one word, so «می‌شود» is one token),
or one other non-space character (punctuation, `#`, `-`, `:` ...). It is deterministic and
version-pinned, so a chunk boundary computed today is the same boundary tomorrow.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

TOKENIZER_VERSION = "qbc14-words-1"
_TOKEN = re.compile(r"[\w‌]+|[^\w\s]")


@dataclass(frozen=True)
class Token:
    text: str
    start: int
    end: int


def tokenize(text: str, offset: int = 0) -> list[Token]:
    """Tokens of `text`. With `offset`, positions are shifted (useful for a slice of a larger text)."""
    return [Token(m.group(0), m.start() + offset, m.end() + offset) for m in _TOKEN.finditer(text)]


def count_tokens(text: str) -> int:
    return sum(1 for _ in _TOKEN.finditer(text))

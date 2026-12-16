"""The search view of a text (the same rules as the index). Provided: do not edit."""

from __future__ import annotations

import re

_MAP = str.maketrans({
    "ي": "ی", "ى": "ی", "ك": "ک",
    **{chr(0x06F0 + i): str(i) for i in range(10)},
    **{chr(0x0660 + i): str(i) for i in range(10)},
    "‌": " ",
})
_DROP = re.compile("[\u064B-\u065F\u0670\u0640\u200E\u200F]")  # harakat, superscript alef, tatweel, LRM/RLM
_SPACE = re.compile(r"\s+")


def normalize_search_text(text: str) -> str:
    """Arabic yeh/kaf to Persian, Persian and Arabic-Indic digits to 0-9, ZWNJ to a space, diacritics and
    tatweel removed, Latin lowercased, whitespace runs collapsed to one space, ends stripped."""
    text = _DROP.sub("", text.translate(_MAP))
    return _SPACE.sub(" ", text.lower()).strip()

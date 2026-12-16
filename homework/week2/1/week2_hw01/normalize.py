"""The search view of a text. The original text is never changed; this is a separate copy.

TODO (step 1): implement normalize_search_text.
"""

from __future__ import annotations


def normalize_search_text(text: str) -> str:
    """Arabic yeh/kaf to Persian, Persian and Arabic-Indic digits to 0-9, ZWNJ to a space, diacritics and
    tatweel removed, Latin lowercased, whitespace runs collapsed to one space, ends stripped."""
    raise NotImplementedError("normalize_search_text")

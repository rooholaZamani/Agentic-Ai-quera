"""Which versions a question may use: the same rule for the dense filter and the sparse branch.

TODO (step 1): implement eligible_where and is_eligible.
"""

from __future__ import annotations


def eligible_where(as_of: str, scope: str) -> dict:
    """A Chroma filter: effective on as_of (start included, end excluded) and in scope."""
    raise NotImplementedError("eligible_where")


def is_eligible(meta: dict, as_of: str, scope: str) -> bool:
    """The same rule as eligible_where, on one chunk's metadata."""
    raise NotImplementedError("is_eligible")

"""Typed results of the answer step.

TODO (step 2): give these models their fields and rules (see the statement). The names,
INSUFFICIENT_REASONS and ERROR_KINDS are fixed.
"""

from __future__ import annotations

from pydantic import BaseModel

INSUFFICIENT_REASONS = ("empty_packet", "model_reported_missing_support")
ERROR_KINDS = ("provider_failure", "budget_exhausted", "malformed_output", "citation_outside_packet", "unsupported_claim")


class Claim(BaseModel):
    """One claim: fact, value and the excerpt ids that support it."""


class ModelAnswer(BaseModel):
    """Exactly what the model must return: status, answer and claims."""


class Answered(BaseModel):
    """status "answered": the text rendered from the verified claims, the claims and the model's own text."""


class InsufficientEvidence(BaseModel):
    """status "insufficient_evidence": one of INSUFFICIENT_REASONS, the fixed text of that reason and the model's own text."""


class AnswerError(BaseModel):
    """status "error" with one of ERROR_KINDS and a detail."""


AnswerResult = Answered | InsufficientEvidence | AnswerError

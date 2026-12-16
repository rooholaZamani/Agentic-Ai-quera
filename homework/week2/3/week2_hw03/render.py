"""What the user reads. Provided: do not edit.

The model's own text is never shown to the user. An accepted answer is rendered from its verified
claims: one fixed sentence per (fact, value) from data/answer_templates.json, in claim order and
without repeats. An abstention gets the fixed sentence of its reason.

    render_answer(claims) -> str        claims: objects with .fact and .value
    abstention_text(reason) -> str      reason: one of INSUFFICIENT_REASONS
"""

from __future__ import annotations

import json

from .config import DATA

TEMPLATES: dict = json.loads((DATA / "answer_templates.json").read_text(encoding="utf-8"))


def render_answer(claims) -> str:
    sentences: list[str] = []
    for claim in claims:
        sentence = TEMPLATES["facts"][claim.fact][claim.value]
        if sentence not in sentences:
            sentences.append(sentence)
    return " ".join(sentences)


def abstention_text(reason: str) -> str:
    return TEMPLATES["insufficient"][reason]

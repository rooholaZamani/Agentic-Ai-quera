"""The final answer: its schema, its validation against this run's facts, and its rendering."""

from __future__ import annotations

from pydantic import BaseModel

from .agent_types import Facts, Resolution
from .schema import IntakeRecord


class FinalAnswer(BaseModel):
    # TODO: the JSON object the model must reply with
    pass


def parse_final_answer(text: str | None) -> FinalAnswer | None:
    """The model's final text as a FinalAnswer, or None when it is not a valid one."""
    # TODO: implement
    raise NotImplementedError


def validate_resolution(answer: FinalAnswer, intake: IntakeRecord | dict, facts: Facts) -> Resolution | None:
    """A Resolution when the answer agrees with the facts of this run, else None (unsupported)."""
    # TODO: implement
    raise NotImplementedError


def render_message(resolution: Resolution, facts: Facts) -> str:
    """Persian text built only from the typed resolution and the facts."""
    # TODO: implement
    raise NotImplementedError

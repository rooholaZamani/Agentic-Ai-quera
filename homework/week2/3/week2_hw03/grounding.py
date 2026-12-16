"""Citation membership, claim support, acceptance and the first stage that failed.

TODO (steps 3 and 4): implement the five functions below.
"""

from __future__ import annotations

from .packer import Packet
from .render import render_answer  # noqa: F401  (accept_answer needs it)
from .results import AnswerError, Answered, AnswerResult, ModelAnswer

STAGES = ("none", "retrieval_miss", "context_selection_loss", "unsupported_generation", "correct_abstention",
          "runtime_error")


def citation_membership(result, packet: Packet) -> bool | None:
    raise NotImplementedError("citation_membership")


def claim_support(answer, packet: Packet, section_facts: dict) -> list[bool]:
    raise NotImplementedError("claim_support")


def accept_answer(answer: ModelAnswer, packet: Packet, section_facts: dict) -> Answered | AnswerError:
    raise NotImplementedError("accept_answer")


def answer_supported(result: AnswerResult, packet: Packet, section_facts: dict, expected: list[dict]) -> bool:
    raise NotImplementedError("answer_supported")


def failure_stage(case: dict, candidates: list[str], packet: Packet, result: AnswerResult, index,
                  section_facts: dict) -> str:
    raise NotImplementedError("failure_stage")

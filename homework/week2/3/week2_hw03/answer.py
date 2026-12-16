"""The answer step: only the packet and the scoped question go to the model, and the output is checked.

TODO (step 2): implement build_messages, parse_model_output and answer_question. AnswerRun is fixed.
"""

from __future__ import annotations

from dataclasses import dataclass

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage  # noqa: F401  (you will need them)

from .booking import ScopedQuestion
from .config import ANSWER_SYSTEM_PROMPT, HUMAN_TEMPLATE  # noqa: F401
from .gateway import BudgetExhausted, ProviderError, ProviderTimeout  # noqa: F401
from .packer import Packet
from .render import abstention_text  # noqa: F401
from .results import AnswerError, AnswerResult, InsufficientEvidence, ModelAnswer  # noqa: F401


@dataclass
class AnswerRun:
    result: AnswerResult
    called: bool                       # was the model called at all?
    usage: dict | None = None          # {"input_tokens", "output_tokens"} when the model reported it


def build_messages(scoped: ScopedQuestion, packet: Packet) -> list[BaseMessage]:
    raise NotImplementedError("build_messages")


def parse_model_output(text: str, packet: Packet) -> ModelAnswer | InsufficientEvidence | AnswerError:
    """A well-formed answer that cites only this packet comes back as the ModelAnswer itself (not yet accepted)."""
    raise NotImplementedError("parse_model_output")


def answer_question(client, scoped: ScopedQuestion, packet: Packet, section_facts: dict) -> AnswerRun:
    """One model call at most. A parsed ModelAnswer goes through grounding.accept_answer before it is returned."""
    raise NotImplementedError("answer_question")

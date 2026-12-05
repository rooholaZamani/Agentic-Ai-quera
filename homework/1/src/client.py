"""The direct API request path: one chat request, one typed call record, no retries."""

from __future__ import annotations

from dataclasses import dataclass

from .config import COHORT_MODEL, MAX_OUTPUT_TOKENS
from .provider import Clock, MonotonicClock, Transport

CHAT_PATH = "/chat/completions"


@dataclass
class ModelCall:
    text: str | None
    request_id: str | None
    model: str
    case_id: str
    prompt_version: str
    mode: str
    max_output_tokens: int
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: float | None
    finish_reason: str | None

    @property
    def estimated_cost_usd(self) -> float | None:
        # TODO: implement
        raise NotImplementedError


class DirectClient:
    def __init__(self, transport: Transport, model: str = COHORT_MODEL, *,
                 max_output_tokens: int = MAX_OUTPUT_TOKENS, clock: Clock | None = None):
        self.transport = transport
        self.model = model
        self.max_output_tokens = max_output_tokens
        self.clock = clock or MonotonicClock()

    def build_request(self, messages: list[dict], max_output_tokens: int | None = None) -> dict:
        # TODO: implement
        raise NotImplementedError

    def complete(self, messages: list[dict], *, case_id: str, prompt_version: str,
                 max_output_tokens: int | None = None) -> ModelCall:
        # TODO: implement
        raise NotImplementedError

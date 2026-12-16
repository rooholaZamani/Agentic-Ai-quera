"""The direct API request path: one chat request, one typed call record, no retries."""

from __future__ import annotations

from dataclasses import dataclass

from .config import COHORT_MODEL, MAX_OUTPUT_TOKENS
from .provider import Clock, MonotonicClock, Transport

CHAT_PATH = "/chat/completions"

from .config import INPUT_USD_PER_MILLION, OUTPUT_USD_PER_MILLION
from .provider import CASE_HEADER, PROMPT_HEADER, ProviderError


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
        if self.input_tokens is None or self.output_tokens is None:
            return None
        return (self.input_tokens * INPUT_USD_PER_MILLION
                + self.output_tokens * OUTPUT_USD_PER_MILLION) / 1_000_000

class DirectClient:
    def __init__(self, transport: Transport, model: str = COHORT_MODEL, *,
                 max_output_tokens: int = MAX_OUTPUT_TOKENS, clock: Clock | None = None):
        self.transport = transport
        self.model = model
        self.max_output_tokens = max_output_tokens
        self.clock = clock or MonotonicClock()

    def build_request(self, messages: list[dict], max_output_tokens: int | None = None) -> dict:
        limit = self.max_output_tokens if max_output_tokens is None else max_output_tokens
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_OUTPUT_TOKENS:
            raise ValueError(f"max_output_tokens must be an integer between 1 and {MAX_OUTPUT_TOKENS}")
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list")
        for m in messages:
            if (not isinstance(m, dict) or m.get("role") not in ("system", "user", "assistant")
                    or not isinstance(m.get("content"), str)):
                raise ValueError("every message needs a valid role and string content")
        return {
            "model": self.model,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
            "max_completion_tokens": limit,
        }

    def complete(self, messages: list[dict], *, case_id: str, prompt_version: str,
                 max_output_tokens: int | None = None) -> ModelCall:
        payload = self.build_request(messages, max_output_tokens)
        headers = {CASE_HEADER: case_id, PROMPT_HEADER: prompt_version}

        start = self.clock.now_ms()
        response = self.transport.post_json(CHAT_PATH, payload, headers)
        elapsed = self.clock.now_ms() - start

        body = response.body if isinstance(response.body, dict) else {}
        if response.status != 200:
            error = body.get("error")
            detail = error.get("message") if isinstance(error, dict) else None
            raise ProviderError("http_error", f"HTTP {response.status}: {detail or 'request failed'}",
                                status=response.status)

        try:
            choice = body["choices"][0]
            text = choice["message"].get("content")
            finish_reason = choice.get("finish_reason")
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise ProviderError("bad_response", "response has no choices[0].message", status=response.status) from exc
        if text is not None and not isinstance(text, str):
            raise ProviderError("bad_response", "message content is not a string", status=response.status)

        usage = body.get("usage") if isinstance(body.get("usage"), dict) else {}
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        mode = getattr(self.transport, "mode", "replay")

        return ModelCall(
            text=text,
            request_id=body.get("id"),
            model=self.model,
            case_id=case_id,
            prompt_version=prompt_version,
            mode=mode,
            max_output_tokens=payload["max_completion_tokens"],
            input_tokens=input_tokens if isinstance(input_tokens, int) else None,
            output_tokens=output_tokens if isinstance(output_tokens, int) else None,
            latency_ms=elapsed if mode == "live" else None,   # [check] latency only in live mode
            finish_reason=finish_reason,
        )

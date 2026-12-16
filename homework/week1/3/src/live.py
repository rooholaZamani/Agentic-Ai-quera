"""Live runs through the course gateway, recorded turn by turn. Provided: do not edit.

Needs `pip install -r requirements-live.txt`. Each live model turn is saved as a script turn, so the
run can be replayed later through your code without another paid call. Automatic retries are off.
"""

from __future__ import annotations

import json
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field

from .config import MAX_OUTPUT_TOKENS, gateway_env


class RecordingChatModel(BaseChatModel):
    """Wraps the live chat model and records every reply as a script turn."""

    inner: Any = None
    turns: list[dict] = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "recording-chat-model"

    def bind_tools(self, tools: list, **kwargs: Any):
        self.inner = self.inner.bind_tools(tools, **kwargs)
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs: Any) -> ChatResult:
        try:
            reply = self.inner.invoke(messages)
        except Exception as exc:  # noqa: BLE001
            self.turns.append({"raise": type(exc).__name__, "error": str(exc)[:300]})
            raise
        usage = dict(reply.usage_metadata) if reply.usage_metadata else None
        self.turns.append({"content": reply.content if isinstance(reply.content, str) else json.dumps(reply.content),
                           "tool_calls": [{"name": c["name"], "args": c["args"], "id": c["id"]} for c in reply.tool_calls],
                           "usage": {k: usage[k] for k in ("input_tokens", "output_tokens", "total_tokens")} if usage else None})
        return ChatResult(generations=[ChatGeneration(message=reply)])


def live_model() -> RecordingChatModel:
    from langchain_openai import ChatOpenAI  # imported lazily: replay never needs it

    env = gateway_env()
    inner = ChatOpenAI(model=env["COURSE_MODEL"], base_url=env["COURSE_API_BASE_URL"], api_key=env["COURSE_API_KEY"],
                       max_retries=0, max_completion_tokens=MAX_OUTPUT_TOKENS, timeout=30)
    return RecordingChatModel(inner=inner)

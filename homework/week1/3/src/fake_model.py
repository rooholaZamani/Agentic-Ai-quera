"""A scripted chat model that emits normal LangChain messages. Provided: do not edit.

Each script turn is one of
    {"tool_calls": [{"name", "args", "id"}], "usage": {...}, "latency_ms": 400}
    {"content": "<final JSON text>", "usage": {...}}
    {"raise": "timeout"}                       the provider call fails
It advances the run's clock by latency_ms (default 400) on every call and records every request
it receives in `requests` (messages and bound tools), so tests can see exactly what was sent.
Calling it more times than the script allows raises ScriptExhausted.
"""

from __future__ import annotations

from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import Field

DEFAULT_LATENCY_MS = 400.0


class ScriptExhausted(RuntimeError):
    pass


class ProviderTimeout(TimeoutError):
    pass


class ScriptedChatModel(BaseChatModel):
    script: list[dict] = Field(default_factory=list)
    clock: Any = None
    requests: list[dict] = Field(default_factory=list)
    position: int = 0

    @property
    def _llm_type(self) -> str:
        return "scripted-chat-model"

    def bind_tools(self, tools: list, **kwargs: Any):
        return self.bind(tools=[convert_to_openai_tool(t) for t in tools], **kwargs)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs: Any) -> ChatResult:
        self.requests.append({"messages": list(messages), "tools": kwargs.get("tools")})
        if self.position >= len(self.script):
            raise ScriptExhausted(f"the script has only {len(self.script)} turns")
        turn = self.script[self.position]
        self.position += 1
        if self.clock is not None:
            self.clock.advance(turn.get("latency_ms", DEFAULT_LATENCY_MS))
        if "raise" in turn:
            raise ProviderTimeout(f"scripted provider failure: {turn['raise']}")
        message = AIMessage(
            content=turn.get("content", ""),
            tool_calls=[{"name": c["name"], "args": c["args"], "id": c["id"], "type": "tool_call"}
                        for c in turn.get("tool_calls", [])],
            usage_metadata=turn.get("usage"),
        )
        return ChatResult(generations=[ChatGeneration(message=message)])

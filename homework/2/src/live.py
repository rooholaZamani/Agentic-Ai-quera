"""Live first-turn proposals through the course gateway. Provided: do not edit.

Needs `pip install -r requirements-live.txt`. Nothing here is imported in replay mode or by the
judge. Automatic retries are off: one call is one attempt.
"""

from __future__ import annotations

import hashlib
import json

from langchain_core.messages import HumanMessage, SystemMessage

from .config import MAX_OUTPUT_TOKENS, gateway_env

SYSTEM = ("You are the campus booking assistant. Use the tools to look up facts. "
          "Propose at most one tool call. If a required booking or room reference is missing, do not call a tool.")


def chat_model():
    from langchain_openai import ChatOpenAI  # imported lazily: replay never needs it

    env = gateway_env()
    return ChatOpenAI(model=env["COURSE_MODEL"], base_url=env["COURSE_API_BASE_URL"], api_key=env["COURSE_API_KEY"],
                      max_retries=0, max_completion_tokens=MAX_OUTPUT_TOKENS, timeout=30)


def request_digest(tools: list, message: str, model: str) -> str:
    """sha256 of what one live turn sends: the model name, the bound tool schemas and both messages."""
    from langchain_core.utils.function_calling import convert_to_openai_tool

    body = {"model": model, "tools": [convert_to_openai_tool(t) for t in tools],
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]}
    text = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def propose(tools: list, message: str, chat=None):
    """One live model turn with the given tools bound. Returns the AIMessage. One call, no retry."""
    model = (chat if chat is not None else chat_model()).bind_tools(tools)
    return model.invoke([SystemMessage(SYSTEM), HumanMessage(message)])

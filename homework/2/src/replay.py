"""Recorded first-turn proposals as LangChain messages. Provided: do not edit.

Each recording row is (catalog_variant, case_id) -> one assistant message with zero or one
tool call, exactly as the model produced it with that catalogue bound.
"""

from __future__ import annotations

import json
from pathlib import Path

from langchain_core.messages import AIMessage

from .config import DATA


def to_ai_message(row: dict) -> AIMessage:
    return AIMessage(
        content=row.get("content", ""),
        tool_calls=[{"name": c["name"], "args": c["args"], "id": c["id"], "type": "tool_call"}
                    for c in row.get("tool_calls", [])],
        usage_metadata=row.get("usage"),
    )


def load_recordings(variant: str, data_dir: Path = DATA) -> dict[str, AIMessage]:
    path = data_dir / "recordings" / f"{variant}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {row["case_id"]: to_ai_message(row) for row in rows}


def first_proposal(message: AIMessage) -> dict | None:
    """The first tool call of a turn as a plain dict, or None when the model made no call."""
    if not message.tool_calls:
        return None
    call = message.tool_calls[0]
    return {"name": call["name"], "args": dict(call["args"]), "id": call["id"]}

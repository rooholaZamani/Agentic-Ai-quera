"""The dispatcher: known tools only, arguments checked before lookup, results checked after."""

from __future__ import annotations

from typing import Literal

from langchain_core.messages import ToolMessage
from pydantic import BaseModel

ErrorCode = Literal["INVALID_ARGUMENTS", "UNKNOWN_TOOL", "NOT_FOUND", "INVALID_RESULT", "TEMPORARY_FAILURE"]


class ToolError(BaseModel):
    code: ErrorCode
    message: str


class ToolResult(BaseModel):
    call_id: str
    tool: str
    status: Literal["ok", "error"]
    data: dict | None = None
    error: ToolError | None = None
    lookups: int = 0

    def content(self) -> str:
        """The compact JSON text the model sees."""
        # TODO: implement
        raise NotImplementedError

    def to_message(self) -> ToolMessage:
        # TODO: implement
        raise NotImplementedError


class Dispatcher:
    def __init__(self, booking_store, rule_store):
        self.booking_store = booking_store
        self.rule_store = rule_store

    def run(self, name: str, args: dict, call_id: str = "direct") -> ToolResult:
        # TODO: implement
        raise NotImplementedError

    def dispatch(self, tool_call: dict) -> ToolMessage:
        """A LangChain tool call ({"name", "args", "id"}) in, a ToolMessage with the same id out."""
        # TODO: implement
        raise NotImplementedError

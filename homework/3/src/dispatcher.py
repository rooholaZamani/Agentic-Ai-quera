"""The dispatcher: known tools only, arguments checked before lookup, results checked after."""

from __future__ import annotations

import json
from typing import Literal

from langchain_core.messages import ToolMessage
from pydantic import BaseModel, ValidationError

from .config import TOOL_NAMES
from .contracts import CONTRACTS
from .stores import TransientBackendError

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
        body = {"status": "ok", "data": self.data} if self.status == "ok" else {
            "status": "error", "error": self.error.model_dump()}
        return json.dumps(body, ensure_ascii=False, separators=(",", ":"))

    def to_message(self) -> ToolMessage:
        return ToolMessage(content=self.content(), tool_call_id=self.call_id, name=self.tool,
                           status="success" if self.status == "ok" else "error", artifact=self)


def _field(error: ValidationError) -> str:
    first = error.errors()[0]
    return ".".join(str(p) for p in first.get("loc", ())) or "arguments"


class Dispatcher:
    def __init__(self, booking_store, rule_store):
        self.booking_store = booking_store
        self.rule_store = rule_store

    def _fail(self, call_id: str, tool: str, code: str, message: str, lookups: int) -> ToolResult:
        return ToolResult(call_id=call_id, tool=tool, status="error", error=ToolError(code=code, message=message),
                          lookups=lookups)

    def run(self, name: str, args: dict, call_id: str = "direct") -> ToolResult:
        if name not in TOOL_NAMES:
            return self._fail(call_id, str(name)[:40], "UNKNOWN_TOOL", "no tool with this name", 0)
        args_model, result_model, _ = CONTRACTS[name]
        try:
            parsed = args_model.model_validate(args if isinstance(args, dict) else {})
        except ValidationError as exc:
            return self._fail(call_id, name, "INVALID_ARGUMENTS", f"invalid argument: {_field(exc)}", 0)
        try:
            if name == "get_booking":
                record = self.booking_store.get(parsed.booking_id)
            else:
                record = self.rule_store.get(parsed.room_id, parsed.topic)
        except TransientBackendError:
            return self._fail(call_id, name, "TEMPORARY_FAILURE", "temporary backend failure, try again later", 1)
        if record is None:
            what = "booking with this id" if name == "get_booking" else "rule for this room and topic"
            return self._fail(call_id, name, "NOT_FOUND", f"no {what}", 1)
        try:
            data = result_model.model_validate(record).model_dump(mode="json")
        except ValidationError:
            return self._fail(call_id, name, "INVALID_RESULT", "the stored record does not match the contract", 1)
        return ToolResult(call_id=call_id, tool=name, status="ok", data=data, lookups=1)

    def dispatch(self, tool_call: dict) -> ToolMessage:
        """A LangChain tool call ({"name", "args", "id"}) in, a ToolMessage with the same id out."""
        return self.run(tool_call.get("name", ""), tool_call.get("args", {}), tool_call.get("id", "")).to_message()

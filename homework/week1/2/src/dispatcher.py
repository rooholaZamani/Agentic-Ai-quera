"""The dispatcher: known tools only, arguments checked before lookup, results checked after."""

from __future__ import annotations

from typing import Literal

from langchain_core.messages import ToolMessage

import json

from pydantic import BaseModel, ValidationError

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
        """The compact JSON text the model sees."""
        if self.status == "ok":
            body = {"status": "ok", "data": self.data}
        else:
            body = {"status": "error", "error": {"code": self.error.code, "message": self.error.message}}
        return json.dumps(body, ensure_ascii=False, separators=(",", ":"))

    def to_message(self) -> ToolMessage:
        return ToolMessage(content=self.content(), tool_call_id=self.call_id, name=self.tool,
                           status="success" if self.status == "ok" else "error", artifact=self)


class Dispatcher:
    def __init__(self, booking_store, rule_store):
        self.booking_store = booking_store
        self.rule_store = rule_store

    def _fail(self, name, call_id, code, message, lookups=0) -> ToolResult:
        return ToolResult(call_id=call_id, tool=name, status="error",
                          error=ToolError(code=code, message=message), lookups=lookups)

    def run(self, name: str, args: dict, call_id: str = "direct") -> ToolResult:
        if name not in CONTRACTS:
            return self._fail(name, call_id, "UNKNOWN_TOOL", "Unknown tool.")
        args_model, result_model, _ = CONTRACTS[name]
        try:
            parsed = args_model.model_validate(args)
        except ValidationError:
            return self._fail(name, call_id, "INVALID_ARGUMENTS", "The arguments do not match the tool contract.")
        try:
            if name == "get_booking":
                record = self.booking_store.get(parsed.booking_id)
            else:
                record = self.rule_store.get(parsed.room_id, parsed.topic)
        except TransientBackendError:  # its text has internal host details: never forward it
            return self._fail(name, call_id, "TEMPORARY_FAILURE", "The data source is temporarily unavailable.", 1)
        if record is None:
            return self._fail(name, call_id, "NOT_FOUND", "No matching record.", 1)
        try:
            data = result_model.model_validate(record).model_dump(mode="json")
        except ValidationError:
            return self._fail(name, call_id, "INVALID_RESULT", "The stored record is invalid.", 1)
        return ToolResult(call_id=call_id, tool=name, status="ok", data=data, lookups=1)

    def dispatch(self, tool_call: dict) -> ToolMessage:
        """A LangChain tool call ({"name", "args", "id"}) in, a ToolMessage with the same id out."""
        return self.run(tool_call.get("name", ""), tool_call.get("args") or {}, tool_call.get("id", "direct")).to_message()


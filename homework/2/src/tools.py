"""The two tools as LangChain StructuredTools, executed through the dispatcher."""

from __future__ import annotations

from langchain_core.tools import StructuredTool


from .contracts import CONTRACTS
from .dispatcher import ToolError, ToolResult


def build_tools(dispatcher) -> list[StructuredTool]:
    def make(name: str) -> StructuredTool:
        args_model, _, description = CONTRACTS[name]

        def call(**kwargs):
            result = dispatcher.run(name, kwargs)
            return result.content(), result

        def invalid(_exc) -> str:  # LangChain validates args before calling us: answer with the same safe text
            error = ToolError(code="INVALID_ARGUMENTS", message="The arguments do not match the tool contract.")
            return ToolResult(call_id="direct", tool=name, status="error", error=error).content()

        return StructuredTool.from_function(func=call, name=name, description=description,
                                            args_schema=args_model, response_format="content_and_artifact",
                                            handle_validation_error=invalid)

    return [make(name) for name in CONTRACTS]


"""The bounded LangChain loop: one tool call per turn, explicit budgets, a typed result."""

from __future__ import annotations

from .agent_types import Limits, RunResult


def run_agent(case_id: str, intake, model, dispatcher, *, clock, limits: Limits | None = None,
              mode: str = "replay") -> RunResult:
    # TODO: implement
    raise NotImplementedError

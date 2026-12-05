"""App-side routing prerequisites for the first model turn."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from .schema import IntakeRecord


class RouteDecision(BaseModel):
    action: Literal["dispatch", "clarify", "no_call", "reject"]
    reason: str | None = None
    call: dict | None = None


def check_route(record: IntakeRecord | dict, proposal: dict | None) -> RouteDecision:
    # TODO: implement
    raise NotImplementedError

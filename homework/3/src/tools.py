"""The two tools as LangChain StructuredTools, executed through the dispatcher."""

from __future__ import annotations

from langchain_core.tools import StructuredTool

from .contracts import (
    GET_BOOKING_DESCRIPTION,
    GET_ROOM_RULES_DESCRIPTION,
    GetBookingArgs,
    GetRoomRulesArgs,
)


def build_tools(dispatcher) -> list[StructuredTool]:
    def get_booking(booking_id: str):
        result = dispatcher.run("get_booking", {"booking_id": booking_id})
        return result.content(), result

    def get_room_rules(room_id: str, topic: str):
        result = dispatcher.run("get_room_rules", {"room_id": room_id, "topic": topic})
        return result.content(), result

    return [
        StructuredTool.from_function(func=get_booking, name="get_booking", description=GET_BOOKING_DESCRIPTION,
                                     args_schema=GetBookingArgs, response_format="content_and_artifact"),
        StructuredTool.from_function(func=get_room_rules, name="get_room_rules", description=GET_ROOM_RULES_DESCRIPTION,
                                     args_schema=GetRoomRulesArgs, response_format="content_and_artifact"),
    ]

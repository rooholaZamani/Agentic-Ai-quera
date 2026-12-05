"""The supplied decision table. Provided: do not edit.

    decide(booking, rule) -> (decision, reason)

Checks run in this order:
    booking status is cancelled                      -> denied   BOOKING_CANCELLED
    no rule for the booking's room and the topic     -> unknown  RULE_NOT_FOUND
    guest_limit with max_guests == 0                 -> denied   GUESTS_NOT_ALLOWED
    guest_limit, requires_host and no host listed    -> denied   HOST_REQUIRED
    guest_limit otherwise                            -> allowed  GUEST_ALLOWED
    local_hours, opens_at <= start time < closes_at  -> allowed  WITHIN_HOURS
    local_hours otherwise                            -> denied   OUTSIDE_HOURS
    equipment_list with at least one item            -> allowed  EQUIPMENT_AVAILABLE
    equipment_list with no item                      -> denied   NO_EQUIPMENT

The start time is the HH:MM part of starts_at_local (Asia/Tehran).
"""

from __future__ import annotations


def decide(booking: dict, rule: dict | None) -> tuple[str, str]:
    if booking["status"] == "cancelled":
        return "denied", "BOOKING_CANCELLED"
    if rule is None:
        return "unknown", "RULE_NOT_FOUND"
    body = rule["rule"]
    if body["kind"] == "guest_limit":
        if body["max_guests"] == 0:
            return "denied", "GUESTS_NOT_ALLOWED"
        if body["requires_host"] and not booking["host_listed"]:
            return "denied", "HOST_REQUIRED"
        return "allowed", "GUEST_ALLOWED"
    if body["kind"] == "local_hours":
        start = booking["starts_at_local"][11:16]
        if body["opens_at"] <= start < body["closes_at"]:
            return "allowed", "WITHIN_HOURS"
        return "denied", "OUTSIDE_HOURS"
    if body["kind"] == "equipment_list":
        return ("allowed", "EQUIPMENT_AVAILABLE") if body["items"] else ("denied", "NO_EQUIPMENT")
    raise ValueError(f"unknown rule kind {body['kind']!r}")

"""Deterministic booking and rule stores with fault hooks. Provided: do not edit.

Every call to `get` counts as one store lookup (`store.lookups`), including a lookup that fails.
A FaultPlan can make a key fail temporarily a number of times, or return a malformed record.
With a clock (anything with `advance(ms)`), every lookup also advances it by LOOKUP_MS.

    key for a booking: "booking:B-207"
    key for a rule:    "rule:R-17:guest_access"
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path

from .config import DATA

LOOKUP_MS = 25.0


class TransientBackendError(Exception):
    """A temporary backend failure. Its message carries internal details that must never reach the model."""


@dataclass
class FaultPlan:
    temporary: dict[str, int] = field(default_factory=dict)
    malformed: dict[str, dict] = field(default_factory=dict)

    def before_lookup(self, key: str) -> None:
        left = self.temporary.get(key, 0)
        if left > 0:
            self.temporary[key] = left - 1
            raise TransientBackendError(f"connection reset by db-replica-2 (10.0.3.7:5432) while reading {key}")

    def after_lookup(self, key: str, record: dict | None) -> dict | None:
        patch = self.malformed.get(key)
        if record is None or patch is None:
            return record
        record = copy.deepcopy(record)
        for name in patch.get("__delete__", []):
            record.pop(name, None)
        for name, value in patch.items():
            if name == "__delete__":
                continue
            if name == "rule" and isinstance(value, dict):
                record["rule"] = {**record.get("rule", {}), **value}
            else:
                record[name] = value
        return record


class BookingStore:
    def __init__(self, records: list[dict], faults: FaultPlan | None = None, clock=None):
        self._records = {r["booking_id"]: copy.deepcopy(r) for r in records}
        self.faults = faults or FaultPlan()
        self.clock = clock
        self.lookups = 0

    def get(self, booking_id: str) -> dict | None:
        self.lookups += 1
        if self.clock is not None:
            self.clock.advance(LOOKUP_MS)
        key = f"booking:{booking_id}"
        self.faults.before_lookup(key)
        return self.faults.after_lookup(key, copy.deepcopy(self._records.get(booking_id)))


class RuleStore:
    def __init__(self, records: list[dict], faults: FaultPlan | None = None, clock=None):
        self._records = {(r["room_id"], r["topic"]): copy.deepcopy(r) for r in records}
        self.faults = faults or FaultPlan()
        self.clock = clock
        self.lookups = 0

    def get(self, room_id: str, topic: str) -> dict | None:
        self.lookups += 1
        if self.clock is not None:
            self.clock.advance(LOOKUP_MS)
        key = f"rule:{room_id}:{topic}"
        self.faults.before_lookup(key)
        return self.faults.after_lookup(key, copy.deepcopy(self._records.get((room_id, topic))))


def load_records(data_dir: Path = DATA) -> tuple[list[dict], list[dict]]:
    bookings = json.loads((data_dir / "bookings.json").read_text(encoding="utf-8"))
    rules = json.loads((data_dir / "room_rules.json").read_text(encoding="utf-8"))
    return bookings, rules


def load_stores(faults: FaultPlan | None = None, data_dir: Path = DATA, clock=None) -> tuple[BookingStore, RuleStore]:
    """Fresh stores over the public data. Both stores share one FaultPlan (and one clock, if given)."""
    faults = faults or FaultPlan()
    bookings, rules = load_records(data_dir)
    return BookingStore(bookings, faults, clock), RuleStore(rules, faults, clock)

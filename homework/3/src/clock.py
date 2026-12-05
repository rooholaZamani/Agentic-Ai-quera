"""A deterministic clock for tests and replay. Provided: do not edit.

Reading the clock never moves it. Only the scripted model (per model turn) and the stores
(per lookup) advance it, so elapsed times do not depend on how often your code reads it.
"""

from __future__ import annotations


class FakeClock:
    def __init__(self, start_ms: float = 0.0):
        self._now = float(start_ms)

    def now_ms(self) -> float:
        return self._now

    def advance(self, ms: float) -> None:
        self._now += float(ms)

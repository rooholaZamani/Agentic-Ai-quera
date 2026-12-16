"""Regression tests for two routing failures you found in the recordings.

Write at least two methods whose names start with test_regression_. Each one rebuilds one failing
case (an intake record and the proposal the model made) and checks that your code now handles it
with no store lookup.
"""

import unittest

from src.routing import check_route
from src.stores import load_stores


def route(record, proposal):
    bookings, rules = load_stores()
    decision = check_route(record, proposal)
    return decision, bookings.lookups + rules.lookups


class TestRoutingRegressions(unittest.TestCase):
    def test_regression_first_failure(self):
        # rt-10: booking question, the model guessed a room tool and used the booking id as room id
        record = {"intent": "booking_policy", "booking_id": "B-140", "room_id": None, "topic": "guest_access",
                  "missing_fields": []}
        proposal = {"name": "get_room_rules", "args": {"room_id": "B-140", "topic": "guest"}, "id": "call_f52ee8a60f1a"}
        decision, lookups = route(record, proposal)
        self.assertEqual((decision.action, decision.reason, lookups), ("reject", "BOOKING_FIRST", 0))

    def test_regression_second_failure(self):
        # rt-14: the model changed B-402 into B402
        record = {"intent": "booking_status", "booking_id": "B-402", "room_id": None, "topic": None,
                  "missing_fields": []}
        proposal = {"name": "get_booking", "args": {"booking_id": "B402"}, "id": "call_7544e8e1487e"}
        decision, lookups = route(record, proposal)
        self.assertEqual((decision.action, decision.reason, lookups), ("reject", "UNVERIFIED_ARGUMENT", 0))



if __name__ == "__main__":
    unittest.main()

"""Public tests: the acceptance examples of the statement. Run: python -m unittest discover tests"""

import unittest

from src.dispatcher import Dispatcher
from src.routing import check_route
from src.stores import FaultPlan, load_stores


def run(call, faults=None):
    bookings, rules = load_stores(faults)
    result = Dispatcher(bookings, rules).run(call["name"], call["args"], "call-1")
    return result, bookings.lookups + rules.lookups


class AcceptanceExamples(unittest.TestCase):
    def test_booking_id_as_room_id_fails_before_lookup(self):
        result, lookups = run({"name": "get_room_rules", "args": {"room_id": "B-104", "topic": "guest_access"}})
        self.assertEqual((result.error.code, lookups), ("INVALID_ARGUMENTS", 0))

    def test_unknown_booking_is_not_found_after_one_lookup(self):
        result, lookups = run({"name": "get_booking", "args": {"booking_id": "B-999"}})
        self.assertEqual((result.error.code, lookups), ("NOT_FOUND", 1))

    def test_room_id_of_wrong_type_is_invalid_result(self):
        faults = FaultPlan(malformed={"booking:B-140": {"room_id": 17}})
        result, lookups = run({"name": "get_booking", "args": {"booking_id": "B-140"}}, faults)
        self.assertEqual((result.error.code, lookups), ("INVALID_RESULT", 1))

    def test_guessed_room_for_booking_question_is_rejected(self):
        record = {"intent": "booking_policy", "booking_id": "B-104", "room_id": None, "topic": "guest_access",
                  "missing_fields": []}
        decision = check_route(record, {"name": "get_room_rules", "args": {"room_id": "R-17", "topic": "guest_access"},
                                        "id": "c1"})
        self.assertEqual(decision.action, "reject")


if __name__ == "__main__":
    unittest.main()

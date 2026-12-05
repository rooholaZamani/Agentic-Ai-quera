"""Sample tests: one happy-path check per step. Run: python -m unittest -v test.sample_test"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.contracts import GetBookingArgs, RuleResult  # noqa: E402
from src.dispatcher import Dispatcher  # noqa: E402
from src.routing import check_route  # noqa: E402
from src.stores import load_stores  # noqa: E402
from src.tools import build_tools  # noqa: E402


class SampleTests(unittest.TestCase):
    def test_step1_contracts_validate_arguments_and_results(self):
        self.assertEqual(GetBookingArgs(booking_id="B-104").booking_id, "B-104")
        rule = json.loads((ROOT / "data" / "room_rules.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(RuleResult.model_validate(rule).rule_id, "RR-17-GUEST")

    def test_step2_tools_are_named_like_the_contracts(self):
        tools = build_tools(Dispatcher(*load_stores()))
        self.assertEqual(sorted(t.name for t in tools), ["get_booking", "get_room_rules"])

    def test_step3_dispatcher_finds_a_booking(self):
        bookings, rules = load_stores()
        result = Dispatcher(bookings, rules).run("get_booking", {"booking_id": "B-104"}, "call-1")
        self.assertEqual((result.status, result.data["room_id"], bookings.lookups), ("ok", "R-17", 1))

    def test_step4_booking_question_starts_with_the_booking(self):
        record = {"intent": "booking_policy", "booking_id": "B-104", "room_id": None, "topic": "guest_access",
                  "missing_fields": []}
        decision = check_route(record, {"name": "get_booking", "args": {"booking_id": "B-104"}, "id": "c1"})
        self.assertEqual(decision.action, "dispatch")

    def test_step5_evidence_files_exist(self):
        self.assertTrue((ROOT / "evidence" / "tool_schemas.json").exists())
        self.assertTrue((ROOT / "evidence" / "routing_and_errors.csv").exists())


if __name__ == "__main__":
    unittest.main()

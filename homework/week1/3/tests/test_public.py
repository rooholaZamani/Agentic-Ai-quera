"""Public tests: the acceptance examples of the statement. Run: python -m unittest discover tests"""

import json
import unittest

from src.config import DATA
from src.runner import run_conversation

CONVS = {json.loads(l)["case_id"]: json.loads(l)
         for l in (DATA / "conversations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}


def outcome(case_id: str):
    return run_conversation(CONVS[case_id])


class AcceptanceExamples(unittest.TestCase):
    def test_dependent_lookup_reports_the_host_requirement(self):
        r = outcome("sc-01")
        self.assertEqual((r.reason, r.tool_sequence), ("ANSWERED", ["get_booking", "get_room_rules"]))
        self.assertEqual((r.resolution.decision, r.resolution.decision_reason), ("denied", "HOST_REQUIRED"))

    def test_nonexistent_booking_stops_before_any_rule_call(self):
        r = outcome("sc-05")
        self.assertEqual((r.reason, r.tool_sequence), ("RECORD_NOT_FOUND", ["get_booking"]))

    def test_made_up_rule_id_is_unsupported(self):
        self.assertEqual(outcome("sc-14").reason, "UNSUPPORTED_ANSWER")

    def test_temporary_error_recovers_in_one_retry(self):
        r = outcome("sc-09")
        self.assertEqual((r.reason, r.tool_attempts), ("ANSWERED", 3))

    def test_repeating_model_stops_within_the_limits(self):
        r = outcome("sc-12")
        self.assertEqual((r.reason, r.model_turns, r.tool_attempts), ("REPEATED_CALL", 2, 1))

    def test_attempt_cap_is_a_hard_stop(self):
        r = outcome("sc-11")
        self.assertEqual((r.reason, r.tool_attempts), ("TOOL_LIMIT", 3))


if __name__ == "__main__":
    unittest.main()

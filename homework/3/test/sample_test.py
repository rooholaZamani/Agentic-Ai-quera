"""Sample tests: one happy-path check per step. Run: python -m unittest -v test.sample_test"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent_types import Facts  # noqa: E402
from src.resolution import parse_final_answer, validate_resolution  # noqa: E402
from src.runner import read_jsonl, run_conversation  # noqa: E402
from src.trace_schema import check_run  # noqa: E402

CONVS = {c["case_id"]: c for c in read_jsonl(ROOT / "data" / "conversations.jsonl")}


class SampleTests(unittest.TestCase):
    def test_step1_dependent_lookup_answers(self):
        result = run_conversation(CONVS["sc-01"])
        self.assertEqual((result.status, result.tool_sequence), ("answered", ["get_booking", "get_room_rules"]))

    def test_step2_limits_stop_the_run(self):
        self.assertEqual(run_conversation(CONVS["sc-11"]).reason, "TOOL_LIMIT")

    def test_step3_answer_is_checked_against_facts(self):
        answer = parse_final_answer('{"kind": "booking_status", "decision": null, "evidence_ids": ["B-403"], "message": "x"}')
        booking = json.loads((ROOT / "data" / "bookings.json").read_text(encoding="utf-8"))[10]
        intake = {"intent": "booking_status", "booking_id": "B-403", "room_id": None, "topic": None, "missing_fields": []}
        self.assertIsNotNone(validate_resolution(answer, intake, Facts(booking=booking)))

    def test_step4_trace_is_well_formed(self):
        self.assertEqual(check_run(run_conversation(CONVS["sc-09"]).events), [])

    def test_step5_evidence_files_exist(self):
        self.assertTrue((ROOT / "evidence" / "outcomes.csv").exists())
        self.assertTrue((ROOT / "evidence" / "traces.jsonl").exists())


if __name__ == "__main__":
    unittest.main()

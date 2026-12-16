"""Runs your regression fixtures (tests/regression_fixture.json) through the agent.

Each fixture is a scripted conversation in the same format as data/conversations.jsonl, with an
`expected` block (status, reason, tool_sequence, model_turns, tool_attempts and, for answers,
decision and evidence_ids) and a `fixes` sentence that says which defect it guards.
"""

import json
import unittest
from pathlib import Path

from src.runner import run_conversation

FIXTURES = json.loads(Path(__file__).with_name("regression_fixture.json").read_text(encoding="utf-8"))


class RegressionFixture(unittest.TestCase):
    def test_at_least_one_fixture_with_an_explanation(self):
        self.assertGreaterEqual(len(FIXTURES), 1)
        for fixture in FIXTURES:
            self.assertGreaterEqual(len(fixture.get("fixes", "").split()), 5)

    def test_fixtures_reproduce_their_expected_outcome(self):
        for fixture in FIXTURES:
            with self.subTest(case=fixture["case_id"]):
                result = run_conversation(fixture)
                want = fixture["expected"]
                self.assertEqual((result.status, result.reason), (want["status"], want["reason"]))
                self.assertEqual(result.tool_sequence, want["tool_sequence"])
                self.assertEqual((result.model_turns, result.tool_attempts), (want["model_turns"], want["tool_attempts"]))


if __name__ == "__main__":
    unittest.main()

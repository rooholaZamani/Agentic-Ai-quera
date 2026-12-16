"""تست‌های نمونهٔ کوئرا. اجرا: python -m unittest -v test.sample_test"""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from week2_hw03 import runner  # noqa: E402
from week2_hw03.answer import answer_question, parse_model_output  # noqa: E402
from week2_hw03.booking import scoped_question  # noqa: E402
from week2_hw03.gateway import ReplayChatModel  # noqa: E402
from week2_hw03.grounding import failure_stage  # noqa: E402
from week2_hw03.index import Index  # noqa: E402
from week2_hw03.packer import Candidate, candidates_from_index, pack  # noqa: E402

DATA = runner.Data()
INDEX = Index()


class SampleTest(unittest.TestCase):
    def test_step1_packer_skips_what_does_not_fit(self):
        long = Candidate("c1", "X@1#a", "واژه " * 300, 20260101, 99991231)
        short = Candidate("c2", "X@1#b", "متن کوتاه", 20260101, 99991231)
        packet = pack([long, short], max_tokens=100)
        self.assertEqual(packet.ids(), ["c2"])
        self.assertEqual(packet.dropped, [{"chunk_id": "c1", "reason": "token_limit"}])

    def test_step2_citation_outside_packet_is_rejected(self):
        packet = pack(candidates_from_index(INDEX, DATA.reference_packs["rq-d09"]))
        text = json.dumps({"status": "answered", "answer": "دو ساعت", "claims": [
            {"fact": "free_cancellation_before", "value": "2_hours", "excerpt_ids": ["ha:NOPE@1#x:0-1"]}]})
        result = parse_model_output(text, packet)
        self.assertEqual((result.status, result.kind), ("error", "citation_outside_packet"))

    def test_step3_timeout_is_a_runtime_error(self):
        packet = pack(candidates_from_index(INDEX, DATA.reference_packs["rq-d05"]))
        run = answer_question(ReplayChatModel(recording={"error": "timeout"}),
                              scoped_question(DATA.cases["rq-d05"], DATA.bookings), packet, DATA.section_facts)
        self.assertEqual((run.result.status, run.result.kind), ("error", "provider_failure"))

    def test_step4_two_source_case_loses_context_in_retrieved_arm(self):
        item = {"item_id": "t", "case_id": "rq-d03", "arm": "retrieved"}
        candidates = DATA.candidates(INDEX, item)
        packet = pack(candidates_from_index(INDEX, candidates))
        recording = ReplayChatModel(recording=DATA.recordings[("rq-d03", "retrieved")])
        run = answer_question(recording, scoped_question(DATA.cases["rq-d03"], DATA.bookings), packet, DATA.section_facts)
        stage = failure_stage(DATA.cases["rq-d03"], candidates, packet, run.result, INDEX, DATA.section_facts)
        self.assertEqual(stage, "context_selection_loss")

    def test_step5_evidence_files_exist(self):
        with (ROOT / "evidence" / "pairs.csv").open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 16)
        traces = (ROOT / "evidence" / "traces.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(traces), 30)


if __name__ == "__main__":
    unittest.main()

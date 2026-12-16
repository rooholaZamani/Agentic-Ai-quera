"""تست‌های نمونهٔ کوئرا. اجرا: python -m unittest -v test.sample_test"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from week2_hw02 import runner  # noqa: E402
from week2_hw02.config import make_config  # noqa: E402
from week2_hw02.index import Index  # noqa: E402
from week2_hw02.metrics import section_ranks  # noqa: E402
from week2_hw02.ranking import dense_ranked, run_case, sparse_ranked  # noqa: E402

INDEX = Index()
CASES = {c["case_id"]: c for c in runner.load_cases("dev")}


class SampleTest(unittest.TestCase):
    def test_step1_filter_drops_superseded_guest_rule(self):
        case = CASES["rq-d24"]
        ids = [cid for cid, _ in dense_ranked(INDEX, case["question"], case["as_of"], case["scope"])]
        self.assertTrue(ids)
        self.assertFalse(any("CP-GUEST@1" in cid or "CP-FAQ@1" in cid for cid in ids))

    def test_step2_bm25_finds_r08_location(self):
        case = CASES["rq-d16"]
        top = sparse_ranked(INDEX, case["question"], case["as_of"], case["scope"])[0][0]
        self.assertTrue(top.startswith("ha:CP-ROOMS@1#r-08:"))

    def test_step3_rerank_keeps_twelve_candidates(self):
        run = run_case(INDEX, CASES["rq-d02"], make_config("hybrid_reranked"))
        self.assertEqual(len(run["stages"]["reranked"]), 12)
        self.assertLessEqual(len(run["packed"]), 4)

    def test_step4_unrecoverable_case_has_no_rank(self):
        case = CASES["rq-d15"]
        run = run_case(INDEX, case, make_config("hybrid_reranked"))
        self.assertEqual(section_ranks(INDEX, run["ranked"], case["required"]), {"CP-BOOKING@1#penalties": None})

    def test_step5_evidence_and_frozen_config(self):
        frozen = json.loads((ROOT / "config" / "frozen.json").read_text(encoding="utf-8"))
        rows = (ROOT / "evidence" / "ranked_results.jsonl").read_text(encoding="utf-8").splitlines()
        held = [json.loads(r) for r in rows if '"split": "heldout"' in r]
        self.assertEqual({r["config_id"] for r in held}, {frozen["config_id"]})
        self.assertEqual(len(held), 16)


if __name__ == "__main__":
    unittest.main()

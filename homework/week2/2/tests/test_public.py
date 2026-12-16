"""Public tests on the development cases. Run: python -m unittest discover tests"""

from __future__ import annotations

import unittest

from week2_hw02 import runner
from week2_hw02.config import make_config
from week2_hw02.eligibility import eligible_where, is_eligible
from week2_hw02.index import Index
from week2_hw02.metrics import mrr_at_k, recall_at_k, section_ranks
from week2_hw02.ranking import rrf, run_case
from week2_hw02.sparse import sparse_tokens

INDEX = Index()
CASES = {c["case_id"]: c for c in runner.load_cases("dev")}


class PublicTests(unittest.TestCase):
    def test_room_codes_stay_one_token(self):
        self.assertEqual(sparse_tokens("اتاق R-17؟"), ["اتاق", "r-17"])

    def test_where_and_python_rule_agree(self):
        ids = set(INDEX.collection.get(where=eligible_where("2026-11-02", "R-17"))["ids"])
        self.assertEqual(ids, {i for i, m in INDEX.metas.items() if is_eligible(m, "2026-11-02", "R-17")})

    def test_rrf_baseline(self):
        fused = rrf([["a", "b"], ["b", "c"]], k=60)
        self.assertEqual([x for x, _ in fused], ["b", "a", "c"])
        self.assertAlmostEqual(fused[0][1], 1 / 62 + 1 / 61, places=9)

    def test_dense_finds_old_guest_rule_on_october_31(self):
        run = run_case(INDEX, CASES["rq-d01"], make_config("dense"))
        ranks = section_ranks(INDEX, run["ranked"], CASES["rq-d01"]["required"])
        self.assertEqual(ranks, {"CP-GUEST@1#after-hours": 1})

    def test_reranking_lifts_the_two_source_case(self):
        case = CASES["rq-d03"]
        ranks = section_ranks(INDEX, run_case(INDEX, case, make_config("hybrid_reranked"))["ranked"], case["required"])
        self.assertEqual(recall_at_k(ranks), 1.0)
        self.assertGreater(mrr_at_k(ranks), 0.0)


if __name__ == "__main__":
    unittest.main()

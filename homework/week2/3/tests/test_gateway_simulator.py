"""The gateway simulator keeps the course contract. Run: python -m unittest tests.test_gateway_simulator"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from week2_hw03.config import MAX_OUTPUT_TOKENS, RESERVE_USD_PER_ATTEMPT
from week2_hw03.gateway import GatewaySimulator

ANSWER = {"content": "{}", "usage": {"input_tokens": 900, "output_tokens": 60}}


class Stopped(BaseException):
    """Stands for a process that stops in the middle of a request."""


def messages(text: str = "پرسش کوتاه") -> list[dict]:
    return [{"role": "system", "content": "سیستم"}, {"role": "human", "content": text}]


class SimulatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def sim(self, faults=None, answer=ANSWER, **kw):
        return GatewaySimulator(self.tmp / "s.json", lambda c, a: answer, {("rq-d05", "retrieved")}, faults, **kw)

    def submit(self, sim, key="k1", text="پرسش کوتاه", pool="protected", case="rq-d05"):
        return sim.submit(pool=pool, key=key, run_id="run-1", case_id=case, arm="retrieved", messages=messages(text))

    def test_duplicate_key_returns_the_same_receipt_without_charge(self):
        sim = self.sim()
        first = self.submit(sim)
        again = self.submit(sim)
        self.assertEqual((again["receipt_id"], again["duplicate"]), (first["receipt_id"], True))
        self.assertEqual(sim.balances()["protected"]["used"], 1)

    def test_same_key_with_other_payload_is_rejected(self):
        sim = self.sim()
        self.submit(sim)
        self.assertEqual(self.submit(sim, text="پرسش دیگر")["reason"], "key_reused_with_different_payload")

    def test_oversized_and_unofficial_requests_take_no_allowance(self):
        sim = self.sim()
        self.assertEqual(self.submit(sim, text="واژهٔ بلند " * 2000)["reason"], "oversized_request")
        self.assertEqual(self.submit(sim, case="rq-x99")["reason"], "not_an_official_case_or_arm")
        self.assertEqual(sim.balances()["protected"]["left"], 20)

    def test_timeout_holds_the_charge_until_reconciled(self):
        sim = self.sim({"rq-d05/retrieved": "timeout"})
        receipt = self.submit(sim)
        self.assertEqual((receipt["state"], sim.balances()["protected"]["held"]), ("unknown", 1))
        self.assertEqual(self.submit(sim)["state"], "unknown", "the same key never dispatches an unknown request again")
        sim.reconcile(receipt["receipt_id"], billed=False)
        self.assertEqual(sim.balances()["protected"]["held"], 0)

    def test_full_practice_pool_leaves_protected_quota(self):
        sim = GatewaySimulator(self.tmp / "p.json", lambda c, a: ANSWER, set())
        for i in range(30):
            self.submit(sim, key=f"p{i}", text=f"پرسش {i}", pool="practice")
        self.assertEqual(self.submit(sim, key="p31", text="x", pool="practice")["reason"], "budget_exhausted")
        self.assertEqual(sim.balances()["protected"]["left"], 20)

    def test_billed_usage_never_goes_over_the_caps(self):
        sim = self.sim(answer={"content": "{}", "usage": {"input_tokens": 900, "output_tokens": 5000}})
        receipt = self.submit(sim)
        self.assertEqual(receipt["usage"]["output_tokens"], MAX_OUTPUT_TOKENS)
        self.assertLessEqual(receipt["charged_usd"], RESERVE_USD_PER_ATTEMPT)

    def test_cohort_ceiling_counts_held_reservations(self):
        sim = self.sim({"rq-d05/retrieved": "timeout"}, cohort_limit_usd=RESERVE_USD_PER_ATTEMPT * 1.5)
        self.assertEqual(self.submit(sim, key="a")["state"], "unknown")
        refused = self.submit(sim, key="b", text="دیگر")
        self.assertEqual(refused["reason"], "cohort_budget_exhausted", "an unknown outcome still holds its reservation")
        self.assertEqual(sim.cohort()["spent_usd"], 0.0)

    def test_a_request_cut_off_mid_flight_becomes_unknown(self):
        def stops(case_id, arm):
            raise Stopped()                       # the process dies after the reservation, before any answer

        with self.assertRaises(Stopped):
            self.submit(GatewaySimulator(self.tmp / "s.json", stops, {("rq-d05", "retrieved")}))
        again = self.submit(self.sim())
        self.assertEqual((again["state"], again["duplicate"]), ("unknown", True))
        self.assertEqual(self.sim().balances()["protected"]["held"], 1, "the reservation stays held until reconciled")

    def test_a_second_request_in_flight_is_refused(self):
        sim = self.sim()
        sim.lock_path.write_text("123", encoding="ascii")
        self.assertEqual(self.submit(sim)["reason"], "rate_limited_one_in_flight")
        self.assertEqual(sim.balances()["protected"]["held"], 0)


if __name__ == "__main__":
    unittest.main()

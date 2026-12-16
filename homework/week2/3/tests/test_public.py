"""Public tests. Run: python -m unittest discover tests"""

from __future__ import annotations

import json
import unittest

from week2_hw03 import runner
from week2_hw03.answer import answer_question
from week2_hw03.booking import scoped_question
from week2_hw03.gateway import ReplayChatModel
from week2_hw03.index import Index
from week2_hw03.packer import candidates_from_index, pack
from week2_hw03.policy import HANDOFF_FIXTURE, UncachedQuestion, answer_policy_question
from week2_hw03.render import render_answer

DATA = runner.Data()
INDEX = Index()


def packet_for(case_id: str, arm: str = "retrieved", budget: int = 1600):
    item = {"item_id": "t", "case_id": case_id, "arm": arm}
    return pack(candidates_from_index(INDEX, DATA.candidates(INDEX, item)), max_tokens=budget)


class PublicTests(unittest.TestCase):
    def test_packet_respects_both_limits(self):
        packet = packet_for("rq-d02")
        self.assertLessEqual(len(packet.excerpts), 4)
        self.assertLessEqual(packet.tokens, 1600)

    def test_reference_packet_holds_both_sources(self):
        packet = packet_for("rq-d02", "reference")
        self.assertEqual([e.section_ref for e in packet.excerpts],
                         ["CP-GUEST@2#after-hours", "R17-ACCESS@1#guest-exception"])

    def test_booking_scope_comes_from_the_booking(self):
        scoped = scoped_question(DATA.cases["rq-d03"], DATA.bookings)
        self.assertEqual((scoped.scope, scoped.booking.guest_approval), ("R-17", False))

    def test_empty_packet_makes_no_call(self):
        model = ReplayChatModel(recording={"content": "{}"})
        scoped = scoped_question(DATA.cases["rq-d12-aug"], DATA.bookings)
        run = answer_question(model, scoped, pack([]), DATA.section_facts)
        self.assertEqual((run.result.status, run.called, len(model.requests)), ("insufficient_evidence", False, 0))

    def test_recorded_answer_is_accepted(self):
        packet = packet_for("rq-d05")
        model = ReplayChatModel(recording=DATA.recordings[("rq-d05", "retrieved")])
        run = answer_question(model, scoped_question(DATA.cases["rq-d05"], DATA.bookings), packet, DATA.section_facts)
        self.assertEqual(run.result.status, "answered")
        self.assertEqual(len(model.requests), 1)

    def test_week1_intake_record_reaches_the_answer_component(self):
        fixture = json.loads(HANDOFF_FIXTURE.read_text(encoding="utf-8"))
        answer = answer_policy_question(fixture["message"], fixture["intake"], fixture["as_of"],
                                        ReplayChatModel(recording=fixture["recording"]))
        self.assertEqual((answer.status, answer.scope, answer.booking_id), ("answered", "R-17", "B-140"))
        with self.assertRaises(UncachedQuestion):
            answer_policy_question("مهمان بعد از ساعت ۱۸ برای B-140؟", fixture["intake"], fixture["as_of"],
                                   ReplayChatModel(recording=fixture["recording"]))

    def test_user_sees_text_rendered_from_the_claims(self):
        packet = packet_for("rq-d02", "reference")
        recording = json.loads(DATA.recordings[("rq-d02", "reference")]["content"])
        recording["answer"] = "پردیس روی مریخ است."
        model = ReplayChatModel(recording={"content": json.dumps(recording, ensure_ascii=False)})
        run = answer_question(model, scoped_question(DATA.cases["rq-d02"], DATA.bookings), packet, DATA.section_facts)
        self.assertEqual(run.result.answer, render_answer(run.result.claims))
        self.assertEqual(run.result.model_text, "پردیس روی مریخ است.")


if __name__ == "__main__":
    unittest.main()

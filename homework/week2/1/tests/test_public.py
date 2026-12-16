"""Public tests on the course corpus. Run: python -m unittest discover tests"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from week2_hw01 import runner
from week2_hw01.chunking import chunk_document, fixed_windows, heading_aware_chunks
from week2_hw01.indexer import import_documents
from week2_hw01.normalize import normalize_search_text
from week2_hw01.store import VectorStore


class PublicTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.docs = {d.ref: d for d in runner.base_docs()}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_normalize_persian_forms(self):
        self.assertEqual(normalize_search_text("كيك ۱۸ و ٢٠"), "کیک 18 و 20")
        self.assertEqual(normalize_search_text("می‌شود  R-17"), "می شود r-17")

    def test_booking_rules_need_two_fixed_windows(self):
        windows = fixed_windows(self.docs["CP-BOOKING@1"])
        self.assertEqual([w.token_count for w in windows], [192, 150])
        self.assertEqual(windows[0].chunk_id, "fw:CP-BOOKING@1:177-1015")

    def test_long_penalties_section_is_split_with_overlap(self):
        pieces = [c for c in heading_aware_chunks(self.docs["CP-BOOKING@1"]) if c.section_ids == ["penalties"]]
        self.assertEqual(len(pieces), 2)
        self.assertLess(pieces[1].start, pieces[0].end)

    def test_every_chunk_text_is_covered_by_staff_vectors(self):
        self.assertEqual(runner.input_differences(), [])

    def test_identical_reimport_changes_nothing(self):
        store = VectorStore(self.tmp, "local")
        import_documents(store, list(self.docs.values()), runner.embedder())
        ids = store.collection("heading_aware").get()["ids"]
        report = import_documents(store, list(self.docs.values()), runner.embedder())
        self.assertEqual(store.collection("heading_aware").get()["ids"], ids)
        self.assertEqual({r["status"] for r in report}, {"unchanged"})

    def test_chunk_text_is_the_source_slice(self):
        doc = self.docs["CP-GUEST@2"]
        for recipe in ("fixed_window", "heading_aware"):
            for c in chunk_document(doc, recipe):
                self.assertEqual(c.text, doc.text[c.start:c.end])


if __name__ == "__main__":
    unittest.main()

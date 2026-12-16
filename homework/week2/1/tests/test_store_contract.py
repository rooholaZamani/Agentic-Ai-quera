"""The store contract, on both backends. The chroma half is skipped when chromadb is not installed
(pip install -r requirements-chroma.txt). Run: python -m unittest tests.test_store_contract"""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

from week2_hw01.store import VectorStore

HAS_CHROMA = importlib.util.find_spec("chromadb") is not None


class Contract:
    backend = "local"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.store = VectorStore(self.tmp / "s", self.backend)
        self.col = self.store.collection("heading_aware")
        self.col.upsert(["a", "b", "c"], [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], ["x", "y", "z"],
                        [{"d": 20261101, "s": "R-17"}, {"d": 20260901, "s": "campus"}, {"d": 20261201, "s": "R-18"}])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_query_sorts_by_cosine_then_id(self):
        hits = self.col.query([1.0, 0.0], 3)
        self.assertEqual([h.id for h in hits], ["a", "c", "b"])
        self.assertAlmostEqual(hits[0].score, 1.0, places=5)

    def test_numeric_range_and_in_filters(self):
        where = {"$and": [{"d": {"$lte": 20261101}}, {"s": {"$in": ["campus", "R-17"]}}]}
        self.assertEqual(self.col.get(where=where)["ids"], ["a", "b"])

    def test_string_range_filter_is_rejected(self):
        with self.assertRaises(ValueError):
            self.col.get(where={"d": {"$lte": "2026-11-01"}})

    def test_two_keys_without_and_are_rejected(self):
        with self.assertRaises(ValueError):
            self.col.get(where={"d": 20261101, "s": "R-17"})

    def test_upsert_replaces_and_delete_removes(self):
        self.col.upsert(["a"], [[0.0, 1.0]], ["x2"], [{"d": 1, "s": "campus"}])
        self.assertEqual(self.col.get(ids=["a"])["documents"], ["x2"])
        self.col.delete(ids=["a", "missing"])
        self.assertEqual(self.col.count(), 2)

    def test_none_metadata_is_rejected(self):
        with self.assertRaises(ValueError):
            self.col.upsert(["n"], [[1.0, 0.0]], ["n"], [{"until": None}])


class LocalContract(Contract, unittest.TestCase):
    backend = "local"


@unittest.skipUnless(HAS_CHROMA, "chromadb is not installed")
class ChromaContract(Contract, unittest.TestCase):
    backend = "chroma"


if __name__ == "__main__":
    unittest.main()

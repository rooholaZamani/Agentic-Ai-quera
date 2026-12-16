"""تست‌های نمونهٔ کوئرا. اجرا: python -m unittest -v test.sample_test"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from week2_hw01 import runner  # noqa: E402
from week2_hw01.chunking import fixed_windows, heading_aware_chunks  # noqa: E402
from week2_hw01.indexer import MetadataError, chunk_metadata, import_documents, validate_metadata  # noqa: E402
from week2_hw01.normalize import normalize_search_text  # noqa: E402
from week2_hw01.store import VectorStore  # noqa: E402


class SampleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.docs = runner.base_docs()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_normalize_yeh_kaf_digits_and_zwnj(self):
        self.assertEqual(normalize_search_text("كارت  ۱۸‌ساعته"), "کارت 18 ساعته")

    def test_corpus_chunk_counts(self):
        self.assertEqual(sum(len(fixed_windows(d)) for d in self.docs), 24)
        self.assertEqual(sum(len(heading_aware_chunks(d)) for d in self.docs), 66)

    def test_metadata_of_first_chunk_is_valid(self):
        doc = self.docs[0]
        meta = chunk_metadata(doc, heading_aware_chunks(doc)[0])
        validate_metadata(meta)
        with self.assertRaises(MetadataError):
            validate_metadata(dict(meta, effective_from="2026-09-01"))

    def test_updates_correct_r22_and_keep_equipment_history(self):
        store = VectorStore(self.tmp, "local")
        import_documents(store, self.docs, runner.embedder())
        report = import_documents(store, runner.update_docs(), runner.embedder())
        status = {(r["recipe"], r["doc"]): r["status"] for r in report}
        self.assertEqual(status[("heading_aware", "R22-ACCESS@1")], "corrected")
        self.assertEqual(status[("heading_aware", "CP-EQUIP@2")], "new_version")
        refs = {m["doc_ref"] for m in store.collection("heading_aware").get(where={"doc_id": "CP-EQUIP"})["metadatas"]}
        self.assertEqual(refs, {"CP-EQUIP@1", "CP-EQUIP@2"})

    def test_evidence_files_exist(self):
        self.assertTrue((ROOT / "evidence" / "chunk_comparison.csv").exists())
        manifest = json.loads((ROOT / "evidence" / "index_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["recipes"]["heading_aware"]["chunks"], 66)


if __name__ == "__main__":
    unittest.main()

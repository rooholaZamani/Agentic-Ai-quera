# راهنمای تمرین هفته دوم: ایندکس آیین‌نامه‌های متغیر

> این راهنما **کد کامل** چهار فایل تمرین و تست‌های شخصی را دارد. کدها روی همین پروژه اجرا و راستی‌آزمایی شده‌اند (تست‌های نمونه، عمومی و شخصی همه قبول؛ `check-inputs` بدون تفاوت). قبل از تحویل، کد را بخوان و بفهم؛ فقط کپی نکن.

## ۱. هدف و مسیر کلی

برای آیین‌نامه‌ها ایندکسی بساز که (۱) منبع دقیق هر تکه (آفست) را نگه دارد، (۲) ایمپورت دوباره چیزی را تکراری نکند، (۳) اصلاح یک سند فقط همان سند را عوض کند و (۴) نسخه تازه تاریخچه را پاک نکند. سپس دو روش چانک را روی ۸ پروب مقایسه کن. مدل زبانی در کار نیست؛ بردارها آماده‌اند.

```text
سند و بخش‌ها ← نرمال‌سازی ← دو روش چانک ← متادیتا + بردار آماده
   ← دو collection ← فیلتر تاریخ/محدوده ← top-5 ← مقایسه و گزارش
```

## ۲. آماده‌سازی

```powershell
cd 'E:\Agentic AI\homework\week2\1'
python --version        # پیشنهاد: 3.12 (روی 3.13 هم اجرا شد)
```

| مسیر | نقش |
| --- | --- |
| `data/` | فقط‌خواندنی: اسناد، آپدیت‌ها، بردارها، `probes.json` |
| `tokenizer.py`, `corpus.py`, `store.py`, `retrieval.py`, `vectors.py`, `runner.py` | آماده؛ **ویرایش نکن** |
| `normalize.py`, `chunking.py`, `indexer.py`, `probes.py` | چهار فایلی که کامل می‌کنی |
| `tests/test_mine.py` | تست‌های شخصی (فایل جدید) |

نکته: نام تابع‌ها را از **کد پروژه** بگیر، نه از PDF؛ مثلاً `normalize_search_text`، `fixed_windows`، `heading_aware_chunks`، `chunk_metadata`، `validate_metadata`، `import_documents`، `compare_recipes` و وضعیت `new_version` (در PDF شکل‌های دیگری آمده).

ترتیب کار: `normalize.py` ← `chunking.py` ← `check-inputs` ← `indexer.py` ← `probes.py` ← تست‌ها ← evidence ← report.

## ۳. مرحله ۱: `week2_hw01/normalize.py` (کد کامل)

قواعد: ي/ى→ی، ك→ک، ارقام فارسی/عربی→لاتین، نیم‌فاصله→فاصله، حذف اعراب (U+064B تا U+065F و U+0670، شامل همزه ٔ)، کشیده، علامت‌های جهت (U+200E/F)، lowercase، فشرده‌سازی `space/tab/\r/\n` و حذف فاصله ابتدا و انتها. نقطه‌گذاری دست‌نخورده می‌ماند. به‌جای `str.split()` از regex استفاده شده تا فاصله‌های یونیکدی غیرمنتظره (مثل NBSP) تغییر نکنند.

```python
"""The search view of a text. The original text is never changed; this is a separate copy."""

from __future__ import annotations

import re

_MAP = str.maketrans(
    "يىك" "۰۱۲۳۴۵۶۷۸۹" "٠١٢٣٤٥٦٧٨٩" "‌",
    "ییک" "0123456789" "0123456789" " ",
)
_REMOVED = {*range(0x064B, 0x0660), 0x0670, 0x0640, 0x200E, 0x200F}
_SPACES = re.compile(r"[ \t\r\n]+")


def normalize_search_text(text: str) -> str:
    text = text.translate(_MAP)
    text = "".join(c for c in text if ord(c) not in _REMOVED)
    return _SPACES.sub(" ", text.lower()).strip(" ")
```

```powershell
python -m unittest -v test.sample_test.SampleTest.test_normalize_yeh_kaf_digits_and_zwnj
```

## ۴. مرحله ۲: `week2_hw01/chunking.py` (کد کامل)

کلاس `Chunk`، ثابت‌ها و `chunk_document` را دست نزن؛ فقط بخش‌های میانی (importها + توابع کمکی + دو تابع اصلی) اضافه می‌شود. نکات الگوریتم:

- **fixed_window:** توکن‌های بدنه (از `body_start`)؛ پنجره ۱۹۲ توکنی، گام ۱۶۰. پنجره‌ای که به آخرین توکن برسد پایان است. `spans` برای هر بخش همپوشان = اشتراک چانک و بخش.
- **heading_aware:** بخش ≤۱۹۲ توکن یک چانک کامل. بخش بلندتر → واحدها: پاراگراف (جداکننده `\n[ \t]*\n`) → اگر >۱۶۰ توکن، جمله (پایان با `. ؟ ? !`) → اگر جمله >۱۶۰، تکه‌های ۱۶۰تایی. بعد واحدها پشت‌سرهم در چانک می‌نشینند تا سقف ۱۹۲؛ چانک بعدی ۳۲ توکن قبل از واحدِ جانیفتاده شروع می‌شود (اگر کمتر از ۳۲ توکن قبلش هست، از اول بخش).
- همه آفست‌ها از توکن‌ها می‌آیند، پس `chunk.text == doc.text[start:end]`.
- شناسه‌ها: `fw:DOC@V:start-end` و `ha:DOC@V#section:start-end`.

```python
"""Two chunking recipes with full provenance: fixed windows and heading-aware chunks.

TODO (step 2): implement fixed_windows and heading_aware_chunks. Chunk, the constants and
chunk_document are fixed: the rest of the project and the judge rely on them.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .corpus import Document
from .normalize import normalize_search_text  # noqa: F401  (you will need it)
from .tokenizer import tokenize  # noqa: F401  (you will need it)

SIZE, OVERLAP = 192, 32
RECIPES = ("fixed_window", "heading_aware")


@dataclass
class Chunk:
    chunk_id: str          # fw:CP-GUEST@2:208-1053  or  ha:CP-GUEST@2#after-hours:640-905
    recipe: str            # "fixed_window" or "heading_aware"
    doc_id: str
    version: str
    start: int             # offsets into the full document text, end exclusive
    end: int
    text: str              # the original text, exactly document.text[start:end]
    search_text: str       # normalize_search_text(text)
    token_count: int
    section_ids: list[str] = field(default_factory=list)   # sections the chunk overlaps, in source order
    spans: list[dict] = field(default_factory=list)        # [{"section_id", "start", "end"}] per overlapped section


_BLANK = re.compile(r"\n[ \t]*\n")
_SENTENCE_END = {".", "؟", "?", "!"}


def _make_chunk(doc: Document, recipe: str, tokens, first: int, last: int, section_id: str | None) -> Chunk:
    """A chunk over tokens[first:last]; offsets come from the tokens, so they index the full text."""
    start, end = tokens[first].start, tokens[last - 1].end
    spans = []
    for sec in doc.sections:
        a, b = max(start, sec.start), min(end, sec.end)
        if a < b:
            spans.append({"section_id": sec.section_id, "start": a, "end": b})
    text = doc.text[start:end]
    if recipe == "fixed_window":
        chunk_id = f"fw:{doc.doc_id}@{doc.version}:{start}-{end}"
    else:
        chunk_id = f"ha:{doc.doc_id}@{doc.version}#{section_id}:{start}-{end}"
    return Chunk(chunk_id, recipe, doc.doc_id, doc.version, start, end, text, normalize_search_text(text),
                 last - first, [s["section_id"] for s in spans], spans)


def fixed_windows(doc: Document, size: int = SIZE, overlap: int = OVERLAP) -> list[Chunk]:
    tokens = tokenize(doc.text[doc.body_start:], doc.body_start)
    chunks, first, step = [], 0, size - overlap
    while first < len(tokens):
        last = min(first + size, len(tokens))
        chunks.append(_make_chunk(doc, "fixed_window", tokens, first, last, None))
        if last == len(tokens):
            break
        first += step
    return chunks


def _pieces(a: int, b: int, size: int) -> list[tuple[int, int]]:
    return [(i, min(i + size, b)) for i in range(a, b, size)]


def _units(text: str, tokens, size: int) -> list[tuple[int, int]]:
    """Units as (first, last) token indexes: paragraphs, then sentences, then size-token pieces."""
    paragraphs, first = [], 0
    for i in range(1, len(tokens)):
        if _BLANK.search(text[tokens[i - 1].end:tokens[i].start]):
            paragraphs.append((first, i))
            first = i
    paragraphs.append((first, len(tokens)))
    units = []
    for a, b in paragraphs:
        if b - a <= size:
            units.append((a, b))
            continue
        sentences, s = [], a
        for i in range(a, b):
            if tokens[i].text in _SENTENCE_END:
                sentences.append((s, i + 1))
                s = i + 1
        if s < b:
            sentences.append((s, b))
        for x, y in sentences:
            units.extend(_pieces(x, y, size) if y - x > size else [(x, y)])
    return units


def heading_aware_chunks(doc: Document, size: int = SIZE, overlap: int = OVERLAP) -> list[Chunk]:
    unit_size = size - overlap
    chunks = []
    for sec in doc.sections:
        tokens = tokenize(doc.text[sec.start:sec.end], sec.start)
        if not tokens:
            continue
        if len(tokens) <= size:
            chunks.append(_make_chunk(doc, "heading_aware", tokens, 0, len(tokens), sec.section_id))
            continue
        units = _units(doc.text, tokens, unit_size)
        first, last = units[0]
        for a, b in units[1:]:
            if b - first <= size:
                last = b
                continue
            chunks.append(_make_chunk(doc, "heading_aware", tokens, first, last, sec.section_id))
            first, last = (a - overlap if a >= overlap else 0), b
        chunks.append(_make_chunk(doc, "heading_aware", tokens, first, last, sec.section_id))
    return chunks


def chunk_document(doc: Document, recipe: str) -> list[Chunk]:
    if recipe == "fixed_window":
        return fixed_windows(doc)
    if recipe == "heading_aware":
        return heading_aware_chunks(doc)
    raise ValueError(f"unknown recipe {recipe!r}")
```

```powershell
python -m week2_hw01 check-inputs          # باید: all chunk texts are covered by the staff vectors
python -m unittest -v test.sample_test.SampleTest.test_corpus_chunk_counts
```

اگر `EmbeddingCacheMiss` یا تفاوتی دیدی، اولین تفاوتِ هر سند را بررسی کن؛ معمولاً علت بقیه است (یک توکن جابه‌جایی مرز یا یک کاراکتر نرمال‌نشده).

## ۵. مرحله ۳: `week2_hw01/indexer.py` (کد کامل)

- `chunk_metadata`: تاریخ‌ها `YYYYMMDD` صحیح؛ پایانِ خالی = `OPEN_END`؛ `section_ids` با ویرگول و بدون فاصله؛ `spans` رشته JSON؛ `content_sha256` = SHA-256 از UTF-8 متن اصلی چانک.
- `validate_metadata`: نبود فیلد/نوع نادرست (`bool` عدد حساب نمی‌شود)، recipe و doc_ref، scope (`campus` یا `R-NN`)، تاریخ واقعی و `until > from`، `start < end`، `token_count > 0`، ساختار و ترتیب spans و قرارگیری‌شان داخل چانک، `search_text` خالی، هش نامعتبر.
- `import_documents`: اول متادیتای **همه** چانک‌ها ساخته و اعتبارسنجی می‌شود (خطا ← هیچ نوشتنی انجام نمی‌شود). سپس برای هر recipe و سند (به ترتیب) با `get(where={"doc_id": ...})` وضعیت فعلی خوانده می‌شود؛ فقط آیدی‌های همان `doc_ref` برای `removed` و `kept` حساب می‌شوند، پس نسخه‌های دیگر دست‌نخورده می‌مانند. فقط چانک‌های `added/updated` بردار می‌گیرند و upsert می‌شوند.

وضعیت‌ها: `new` (هیچ چانکی از این `doc_id` نبود) · `new_version` (فقط نسخه‌های دیگر بود) · `corrected` (همین نسخه بود و چیزی اضافه/عوض/حذف شد) · `unchanged`.

```python
"""Chunk metadata, its validation, and a repeatable import into one collection per recipe.

TODO (step 3): implement chunk_metadata, validate_metadata and import_documents.
REQUIRED_METADATA and MetadataError are fixed: the judge reads your collections through them.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date

from .chunking import RECIPES, chunk_document  # noqa: F401  (you will need them)
from .retrieval import OPEN_END, date_number  # noqa: F401  (you will need them)

REQUIRED_METADATA = {
    "recipe": str, "doc_id": str, "version": str, "doc_ref": str, "title": str, "scope": str,
    "effective_from": int, "effective_until": int, "source_path": str,
    "start": int, "end": int, "token_count": int,
    "section_ids": str, "spans": str, "search_text": str, "content_sha256": str,
}


class MetadataError(ValueError):
    """Chunk metadata that must not reach the store."""


def chunk_metadata(doc, chunk) -> dict:
    """The metadata stored next to one chunk."""
    until = doc.effective_until
    return {
        "recipe": chunk.recipe,
        "doc_id": doc.doc_id,
        "version": doc.version,
        "doc_ref": doc.ref,
        "title": doc.title,
        "scope": doc.scope,
        "effective_from": date_number(doc.effective_from),
        "effective_until": date_number(until) if until else OPEN_END,
        "source_path": doc.source_path,
        "start": chunk.start,
        "end": chunk.end,
        "token_count": chunk.token_count,
        "section_ids": ",".join(chunk.section_ids),
        "spans": json.dumps(chunk.spans, ensure_ascii=False),
        "search_text": chunk.search_text,
        "content_sha256": hashlib.sha256(chunk.text.encode("utf-8")).hexdigest(),
    }


def _real_date(value: int) -> bool:
    try:
        date(value // 10000, value // 100 % 100, value % 100)
    except ValueError:
        return False
    return True


def validate_metadata(meta: dict) -> None:
    """Raise MetadataError when a field is missing, has the wrong type, or is inconsistent."""
    if not isinstance(meta, dict):
        raise MetadataError("metadata must be a dict")
    for key, kind in REQUIRED_METADATA.items():
        if key not in meta:
            raise MetadataError(f"missing field {key}")
        value = meta[key]
        if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
            raise MetadataError(f"{key} must be {kind.__name__}")
    if meta["recipe"] not in RECIPES:
        raise MetadataError("unknown recipe")
    if meta["doc_ref"] != f"{meta['doc_id']}@{meta['version']}":
        raise MetadataError("doc_ref does not match doc_id and version")
    if meta["scope"] != "campus" and not re.fullmatch(r"R-[0-9]{2}", meta["scope"]):
        raise MetadataError("scope must be campus or R-NN")
    for key in ("effective_from", "effective_until"):
        if not _real_date(meta[key]):
            raise MetadataError(f"{key} is not a real date")
    if meta["effective_until"] <= meta["effective_from"]:
        raise MetadataError("effective_until must be after effective_from")
    if meta["start"] < 0 or meta["start"] >= meta["end"]:
        raise MetadataError("start must be smaller than end")
    if meta["token_count"] <= 0:
        raise MetadataError("token_count must be positive")
    ids = meta["section_ids"].split(",") if meta["section_ids"] else []
    if not ids or "" in ids:
        raise MetadataError("section_ids is empty or malformed")
    try:
        spans = json.loads(meta["spans"])
    except ValueError as error:
        raise MetadataError("spans is not valid JSON") from error
    if not isinstance(spans, list) or len(spans) != len(ids):
        raise MetadataError("spans must list the same sections as section_ids")
    for sid, span in zip(ids, spans):
        if not isinstance(span, dict) or span.get("section_id") != sid:
            raise MetadataError("spans must follow section_ids order")
        a, b = span.get("start"), span.get("end")
        if any(not isinstance(x, int) or isinstance(x, bool) for x in (a, b)):
            raise MetadataError("span offsets must be integers")
        if not (meta["start"] <= a < b <= meta["end"]):
            raise MetadataError("span is outside the chunk")
    if not meta["search_text"].strip():
        raise MetadataError("search_text is empty")
    if not re.fullmatch(r"[0-9a-f]{64}", meta["content_sha256"]):
        raise MetadataError("content_sha256 must be 64 lowercase hex characters")


def import_documents(store, docs, embedder, recipes=RECIPES) -> list[dict]:
    """Import every document into every recipe's collection (repeatable)."""
    docs = list(docs)
    built = {}
    for recipe in recipes:                      # build and validate everything before the first write
        for doc in docs:
            rows = []
            for chunk in chunk_document(doc, recipe):
                meta = chunk_metadata(doc, chunk)
                validate_metadata(meta)
                rows.append((chunk, meta))
            built[recipe, doc.ref] = rows
    report = []
    for recipe in recipes:
        col = store.collection(recipe)
        for doc in docs:
            rows = built[recipe, doc.ref]
            old = col.get(where={"doc_id": doc.doc_id})
            before = {i: (d, m) for i, d, m in zip(old["ids"], old["documents"], old["metadatas"])}
            same = {i for i, (_, m) in before.items() if m["doc_ref"] == doc.ref}
            wanted = {chunk.chunk_id: (chunk, meta) for chunk, meta in rows}
            added = [i for i in wanted if i not in same]
            removed = [i for i in same if i not in wanted]
            changed = [i for i in wanted if i in same and (wanted[i][0].text, wanted[i][1]) != before[i]]
            kept = len(wanted) - len(added) - len(changed)
            if removed:
                col.delete(ids=removed)
            todo = [wanted[i] for i in wanted if i in added or i in changed]
            if todo:
                vectors = embedder.embed_passages([m["search_text"] for _, m in todo])
                col.upsert([c.chunk_id for c, _ in todo], vectors, [c.text for c, _ in todo],
                           [m for _, m in todo])
            if not before:
                status = "new"
            elif not same:
                status = "new_version"
            else:
                status = "corrected" if (added or removed or changed) else "unchanged"
            report.append({"recipe": recipe, "doc": doc.ref, "status": status, "added": len(added),
                           "updated": len(changed), "removed": len(removed), "kept": kept})
    return report
```

```powershell
python -m unittest -v tests.test_public.PublicTests.test_identical_reimport_changes_nothing
python -m unittest -v test.sample_test.SampleTest.test_updates_correct_r22_and_keep_equipment_history
```

## ۶. مرحله ۴: `week2_hw01/probes.py` (کد کامل)

منطق هر ردیف:

- بردار پرسش از `embed_query(normalize_search_text(question))`؛ جست‌وجو با `search(..., as_of, scope, TOP_K)`.
- جمله شاهد = **اولین** جایگاه آن جمله داخل همان بخش سند (`str.find` در بازه بخش).
- `matched`: بخش لازمی که یکی از ۵ چانک **کل** جمله شاهد را (با آفست) در خود دارد.
- `evidence_split=yes`: جمله شاهد در هیچ چانکی از **کل collection** آن doc_ref جا نشود.
- `duplicate_tokens` = جمع `token_count` پنج چانک − تعداد توکن‌های متمایز (با آفست واقعی `(doc_ref, start)`).
- `observations`: اول `matched_all`/`section_missed`، بعد در صورت نیاز `evidence_split` و `duplicate_overlap` با `;`. لیست‌ها با `|`.

```python
"""Dense retrieval on the development probes, once per recipe, and what each recipe did to the evidence.

TODO (step 4): implement compare_recipes. COMPARISON_COLUMNS and TOP_K are fixed.
"""

from __future__ import annotations

import json

from .chunking import RECIPES  # noqa: F401  (you will need it)
from .normalize import normalize_search_text  # noqa: F401
from .retrieval import search  # noqa: F401
from .tokenizer import tokenize  # noqa: F401

COMPARISON_COLUMNS = ["case_id", "recipe", "retrieved_chunk_ids", "retrieved_sections", "required_sections",
                      "matched_sections", "coverage", "evidence_split", "duplicate_tokens", "observations"]
TOP_K = 5


def _evidence_range(doc, section_id: str, sentence: str):
    sec = next(s for s in doc.sections if s.section_id == section_id)
    at = doc.text.find(sentence, sec.start, sec.end)
    return (at, at + len(sentence)) if at >= 0 else None


def compare_recipes(store, embedder, probes: list[dict], docs) -> list[dict]:
    by_ref = {d.ref: d for d in docs}
    rows = []
    for probe in probes:
        vector = embedder.embed_query(normalize_search_text(probe["question"]))
        needed = []
        for item in probe["required"]:
            doc_ref, _, section_id = item["section"].partition("#")
            needed.append((item["section"], doc_ref, _evidence_range(by_ref[doc_ref], section_id, item["evidence"])))
        for recipe in RECIPES:
            hits = search(store, recipe, vector, probe["as_of"], probe["scope"], TOP_K)
            metas = [h.metadata for h in hits]
            retrieved = []
            for m in metas:
                for span in json.loads(m["spans"]):
                    ref = f"{m['doc_ref']}#{span['section_id']}"
                    if ref not in retrieved:
                        retrieved.append(ref)
            matched = [ref for ref, doc_ref, rng in needed
                       if rng and any(m["doc_ref"] == doc_ref and m["start"] <= rng[0] and rng[1] <= m["end"]
                                      for m in metas)]
            split = False
            for _, doc_ref, rng in needed:
                stored = store.collection(recipe).get(where={"doc_ref": doc_ref})["metadatas"]
                if not rng or not any(m["start"] <= rng[0] and rng[1] <= m["end"] for m in stored):
                    split = True
            covered = set()
            for m in metas:
                for tok in tokenize(by_ref[m["doc_ref"]].text[m["start"]:m["end"]], m["start"]):
                    covered.add((m["doc_ref"], tok.start))
            duplicate = sum(m["token_count"] for m in metas) - len(covered)
            labels = ["matched_all" if len(matched) == len(needed) else "section_missed"]
            if split:
                labels.append("evidence_split")
            if duplicate > 0:
                labels.append("duplicate_overlap")
            rows.append({
                "case_id": probe["case_id"], "recipe": recipe,
                "retrieved_chunk_ids": "|".join(h.id for h in hits),
                "retrieved_sections": "|".join(retrieved),
                "required_sections": "|".join(ref for ref, _, _ in needed),
                "matched_sections": "|".join(matched),
                "coverage": f"{len(matched)}/{len(needed)}",
                "evidence_split": "yes" if split else "no",
                "duplicate_tokens": str(duplicate),
                "observations": ";".join(labels),
            })
    return rows
```

## ۷. تست‌های شخصی: `tests/test_mine.py` (کد کامل)

سه سناریوی پیشنهادی صورت سؤال: جمله بسیار بلند، اصلاحی که چانک کمتر می‌سازد، متادیتای نامعتبر.

```python
"""My own tests: long sentence, a correction that shrinks, invalid metadata."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from week2_hw01 import runner
from week2_hw01.chunking import heading_aware_chunks
from week2_hw01.corpus import parse_document
from week2_hw01.indexer import MetadataError, chunk_metadata, import_documents, validate_metadata
from week2_hw01.store import VectorStore


def make_doc(body: str, version: str = "1"):
    text = ("---\ndoc_id: T-DOC\nversion: " + version + "\ntitle: t\nscope: campus\n"
            "effective_from: 2026-11-01\neffective_until:\nsection_ids: one\n---\n\n## One\n\n" + body)
    return parse_document(text, "t.md")


class MineTests(unittest.TestCase):
    def test_very_long_sentence_is_cut_into_160_token_pieces(self):
        doc = make_doc(" ".join(["کلمه"] * 400) + ".")
        chunks = heading_aware_chunks(doc)
        self.assertGreater(len(chunks), 2)
        self.assertTrue(all(c.token_count <= 192 for c in chunks))
        self.assertEqual(chunks[0].start, doc.sections[0].start)
        self.assertEqual(chunks[-1].end, doc.sections[0].end)

    def test_shrinking_correction_removes_old_chunks(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        store = VectorStore(tmp, "local")
        long_doc, short_doc = make_doc("a " * 300), make_doc("a b c")

        class Fake:
            def embed_passages(self, texts):
                return [[1.0, 0.0] for _ in texts]

        import_documents(store, [long_doc], Fake(), ("heading_aware",))
        before = store.collection("heading_aware").count()
        row = import_documents(store, [short_doc], Fake(), ("heading_aware",))[0]
        self.assertEqual(row["status"], "corrected")
        self.assertGreater(row["removed"], 0)
        self.assertLess(store.collection("heading_aware").count(), before)

    def test_invalid_metadata_is_rejected(self):
        doc = runner.base_docs()[0]
        meta = chunk_metadata(doc, heading_aware_chunks(doc)[0])
        validate_metadata(meta)
        for bad in (dict(meta, start=True), dict(meta, scope="R-1"), dict(meta, content_sha256="A" * 64),
                    dict(meta, effective_until=meta["effective_from"]), dict(meta, spans="[]")):
            with self.assertRaises(MetadataError):
                validate_metadata(bad)


if __name__ == "__main__":
    unittest.main()
```

## ۸. ساخت ایندکس، شواهد، تست

```powershell
python -m week2_hw01 check-inputs
python -m week2_hw01 build --fresh --backend local
python -m week2_hw01 build --updates --backend local | Tee-Object -FilePath update-log.txt
python -m week2_hw01 probe rq-d02 --backend local
python -m week2_hw01 evidence --backend local
python -m unittest -v test.sample_test
python -m unittest discover tests -v
```

نتیجه اجرای راستی‌آزمایی‌شده (روی لینوکس، پایتون ۳٫۱۳، backend محلی):

- `build --fresh`: `fixed_window` = ۲۴ چانک، `heading_aware` = ۶۶ چانک.
- `evidence`: ۱۶ ردیف؛ manifest: ۱۶ سند، ۱۹ نسخه، ۶۵ بخش.
- `test.sample_test`: ۵ تست OK. `discover tests`: ۲۱ تست OK (۶ تست Chroma بدون `chromadb` رد می‌شوند).
- گزارش `build --updates` (فقط ردیف‌های غیر unchanged):

| recipe | سند | status | added | updated | removed | kept |
| --- | --- | --- | --- | --- | --- | --- |
| fixed_window | R22-ACCESS@1 | corrected | 1 | 0 | 1 | 0 |
| fixed_window | CP-EQUIP@1 | corrected | 1 | 0 | 1 | 0 |
| fixed_window | CP-EQUIP@2 | new_version | 1 | 0 | 0 | 0 |
| heading_aware | R22-ACCESS@1 | corrected | 2 | 0 | 3 | 0 |
| heading_aware | CP-EQUIP@1 | corrected | 3 | 0 | 3 | 0 |
| heading_aware | CP-EQUIP@2 | new_version | 3 | 0 | 0 | 0 |

بعد از آپدیت: `fixed_window` = ۲۵ و `heading_aware` = ۶۸ چانک. اعداد را روی سیستم خودت دوباره تولید و در `report.md` همان‌ها را بنویس.

نمونه `evidence/chunk_comparison.csv` (خلاصه): در همه پروب‌ها `heading_aware` کامل match می‌شود و `duplicate_tokens` آن اغلب ۰ است؛ `fixed_window` در `rq-d21` شاهد را شکسته می‌بیند (`0/1`، `evidence_split=yes`) و در `rq-d01`, `rq-d02`, `rq-d10`, `rq-d17` توکن تکراری ۳۲ و در `rq-d05`, `rq-d06` برابر ۶۴ دارد. برای یک مزیت/عیب هر روش، حداقل دو `case_id` را در گزارش بیاور.

**هشدار:** `build --fresh` collectionهای `index_store/` را پاک می‌کند. `evidence` از **اسناد پایه** و در پوشه موقت می‌سازد، نه از ایندکس آپدیت‌شده.

## ۹. گزارش، ارائه، تحویل

- `report.md`: سه بخش (ساختن دوباره ایندکس، مقایسه دو روش، اصلاح و ورژن تازه) را با عددهای اجرای خودت پر کن؛ برای تفاوت اصلاح `R22-ACCESS@1` با نسخه تازه `CP-EQUIP@2` از جدول بالا استفاده کن (اصلاح: حذف چانک‌های کهنه همان نسخه؛ نسخه تازه: `removed=0` و تاریخچه حفظ).
- `presentation.md`: قالب Marp؛ با نتایج واقعی پر شده است.
- بسته تحویل (از ریشه تمرین):

```powershell
python -m zipfile -c submission.zip week2_hw01 tests evidence report.md
python -m zipfile -l submission.zip
```

مسیرها باید با `week2_hw01/`، `tests/`، `evidence/` شروع شوند و `report.md` در ریشه باشد؛ `index_store/` نباید داخل ZIP باشد.

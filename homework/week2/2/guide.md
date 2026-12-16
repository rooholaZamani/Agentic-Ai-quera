# راهنمای تمرین ۲: وقتی بازیابی شاهد را جا می‌اندازد

این تمرین بازیابی dense، BM25، ترکیب RRF و rerank را روی ایندکس آماده مقایسه می‌کند. صورت کامل سؤال در صفحه کوئرا مطالعه شده است. نمونه کدهای این راهنما فقط بخش‌های مشخص‌شده‌اند؛ بقیه TODOها را نیز باید مطابق قرارداد پایین کامل کنی.

## ۱. آماده‌سازی

```powershell
cd 'E:\Agentic AI\homework\week2\2'
python --version
python -m unittest -v test.sample_test
```

README پایتون ۳٫۱۲ و backend محلی بدون نصب پکیج را پیشنهاد می‌کند. شکست تست‌ها پیش از تکمیل TODOها طبیعی است. فایل‌های مجاز پیاده‌سازی: `week2_hw02/eligibility.py`, `sparse.py`, `ranking.py`, `metrics.py`. داده‌ها، `config.py`، `index.py` و `packer.py` آماده‌اند. corpus شامل ۶۶ چانک، dev شامل ۲۴ کیس برچسب‌دار و held-out شامل ۱۶ کیس بدون برچسب است. embedding و rerank آفلاین هستند.

## ۲. فیلتر یکسان در هر دو مسیر

در `eligibility.py` دو تابع را با این نسخه جایگزین کن:

```python
from datetime import date

def _day(as_of: str) -> int:
    d = date.fromisoformat(as_of)
    return d.year * 10000 + d.month * 100 + d.day

def eligible_where(as_of: str, scope: str) -> dict:
    day = _day(as_of)
    scopes = ["campus"] if scope == "campus" else ["campus", scope]
    return {"$and": [
        {"effective_from": {"$lte": day}},
        {"effective_until": {"$gt": day}},
        {"scope": {"$in": scopes}},
    ]}

def is_eligible(meta: dict, as_of: str, scope: str) -> bool:
    day = _day(as_of)
    return (meta["effective_from"] <= day < meta["effective_until"]
            and meta["scope"] in (["campus"] if scope == "campus" else ["campus", scope]))
```

تاریخ شروع شامل و پایان مستثنا است. در `ranking.dense_ranked` بردار `index.query_vector` و فیلتر بالا را به collection بده؛ در `sparse_ranked`، با `is_eligible` کاندیدها را فیلتر کن. امضای دقیق query را در `store.py` و داده‌های Index را در `index.py` ببین.

```powershell
python -m unittest -v tests.test_public.PublicTests.test_where_and_python_rule_agree
```

## ۳. توکن واژگانی و BM25

در `sparse.py` این import و تابع را اضافه کن. کدهای اتاق/رزرو مانند `r-17` باید یک توکن بمانند:

```python
import re

def sparse_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]-[0-9]+|\w+", normalize_search_text(text))
```

سپس `BM25.__init__`, `score`, `rank` را بنویس. آمار روی **همه** متن‌ها است و نه فقط کاندیدهای مجاز. برای هر توکن متمایز پرسش به ترتیب اولین حضور:

```text
idf = log(1 + (N - df + 0.5) / (df + 0.5))
score += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * length / avgdl))
```

`k1=1.2`, `b=0.75`؛ امتیاز را تا ۶ رقم اعشار گرد کن؛ فقط امتیاز مثبت را نگه دار، مرتب‌سازی امتیاز نزولی و سپس شناسه صعودی است. مجموعه خالی را نیز مدیریت کن. `sparse_ranked` باید مدل را از `index.search_texts` بسازد و فقط شناسه‌های مجاز را rank کند.

## ۴. RRF، rerank و اجرای کیس

در `ranking.py` می‌توانی تابع `rrf` را این‌طور بنویسی:

```python
def rrf(branches: list[list[str]], k: int = RRF_K, depth: int = DEPTH) -> list[tuple[str, float]]:
    scores = {}
    for branch in branches:
        for rank, chunk_id in enumerate(branch[:depth], 1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / (k + rank)
    rows = [(cid, round(score, 9)) for cid, score in scores.items()]
    return sorted(rows, key=lambda row: (-row[1], row[0]))
```

در `rerank` فقط `top` شناسه اول fused را امتیاز بده؛ مساوی‌ها ابتدا ترتیب fused و بعد شناسه دارند. `run_case` مراحل تعیین‌شده در `STAGES` را اجرا می‌کند، در hybrid دوازده نتیجه اول RRF را نگه می‌دارد و خروجی `{"stages": ..., "ranked": ..., "packed": ...}` می‌دهد. برای packed تابع آماده `pack(ranked, index.texts)` را به کار ببر. امضا و قالب خروجی `index.rerank_score` و query را از `index.py` بخوان.

## ۵. معیارها و trace

در `metrics.py` مطابق امضاهای موجود:

- `section_ranks`: اولین چانکی که کل شاهد را دارد پیدا کن. رتبه برابر یک به‌علاوه تعداد بخش‌های **متمایز** قبل از آن است، بدون شمردن خود بخش هدف.
- `recall_at_k`: سهم بخش‌های لازم با رتبه حداکثر k؛ `mrr_at_k`: معکوس بهترین رتبه مجاز یا صفر.
- `packed_sections`: وجود کل جمله شاهد در یک تکه packed را بررسی کن.
- `gold_trace`: رتبه هر مرحله، اولین مرحله حضور و اولین مرحله بعدی که شاهد از دست می‌رود را ثبت کن. مسیرهای موازی dense و bm25 را در جست‌وجوی lost-at به‌عنوان از دست رفتن پشت‌سرهم حساب نکن. شاهدی که هیچ‌جا پیدا نشده `lost_at=candidates` دارد.
- `summarize`: ابتدا `all` و بعد دسته‌های `SLICES`؛ میانگین‌ها فقط روی کیس‌های جواب‌دار و اعشار با چهار رقم. سهم بسته دومنبعی، پوشش ناقص و تعداد تکه‌های کیس‌های بی‌جواب را جداگانه حساب کن.

## ۶. ارزیابی و تحویل

```powershell
python -m week2_hw02 evaluate
python -m week2_hw02 run --variant hybrid --case rq-d03
python -m week2_hw02 freeze --variant hybrid
python -m week2_hw02 evaluate
python -m week2_hw02 score
python -m unittest -v test.sample_test
python -m unittest discover tests -v
```

`hybrid` فقط مثال دستور است؛ بعد از مشاهده نتایج **dev** کانفیگ مناسب را انتخاب کن، نه با نگاه به held-out. دست‌کم سه تست مستقل در `tests/test_mine.py` بنویس. `score` باید تطابق با CSV را گزارش کند. گزارش و ارائه را با نتایج واقعی کامل کن. تحویل:

```powershell
python -m zipfile -c submission.zip week2_hw02 config tests evidence report.md
python -m zipfile -l submission.zip
```

خروجی شامل `config/frozen.json`, `evidence/ranked_results.jsonl`, `evidence/retrieval_metrics.csv` است. ZIP را از نظر مسیرهای ریشه بررسی کن؛ اسلاید جزو فهرست اجباری نیست.

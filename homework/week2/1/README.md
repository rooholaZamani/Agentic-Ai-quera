# ایندکسی برای آیین‌نامه‌هایی که عوض می‌شوند

این پوشه پروژهٔ اولیهٔ تمرین است. شرح کامل کار در صفحهٔ تمرین در کوئرا آمده است.

## نصب

این تمرین با کتابخانهٔ استاندارد پایتون ۳٫۱۲ اجرا می‌شود و نصب پکیج لازم ندارد. اگر بخواهید همین ایندکس را روی Chroma واقعی هم ببینید، این را نصب کنید:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-chroma.txt
```

## دستورها

| کار | دستور |
| :-: | :-: |
| اجرای تست‌های نمونهٔ کوئرا | `python -m unittest -v test.sample_test` |
| اجرای تست‌های خودمان | `python -m unittest discover tests` |
| مقایسهٔ متن چانک‌ها با ورودی‌های بردارهای آماده | `python -m week2_hw01 check-inputs` |
| ساختن ایندکس در `index_store/` | `python -m week2_hw01 build --fresh` |
| اعمال آپدیت‌ها روی همان ایندکس | `python -m week2_hw01 build --updates` |
| دیدن ۵ نتیجهٔ اول هر روش برای یک پروب | `python -m week2_hw01 probe rq-d02` |
| ساختن شواهد در `evidence/` | `python -m week2_hw01 evidence` |

بردارهای `data/fixtures/` را تیم دوره یک بار با مدل `intfloat/multilingual-e5-small` حساب کرده است. هیچ دستوری به شبکه یا مدل زبانی وصل نمی‌شود.

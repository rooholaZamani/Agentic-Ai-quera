# وقتی بازیابی شاهد را جا می‌اندازد

این پوشه پروژهٔ اولیهٔ تمرین است. شرح کامل کار در صفحهٔ تمرین در کوئرا آمده است.

## نصب

این تمرین با کتابخانهٔ استاندارد پایتون ۳٫۱۲ اجرا می‌شود و نصب پکیج لازم ندارد. برای دیدن همین ایندکس روی Chroma واقعی، `requirements-chroma.txt` را نصب کنید و در دستور `run` گزینهٔ `--backend chroma` را بدهید.

## دستورها

| کار | دستور |
| :-: | :-: |
| اجرای تست‌های نمونهٔ کوئرا | `python -m unittest -v test.sample_test` |
| اجرای تست‌های خودمان | `python -m unittest discover tests` |
| دیدن همهٔ مرحله‌های یک کانفیگ روی یک کیس | `python -m week2_hw02 run --variant hybrid_reranked --case rq-d03` |
| فریز کردن کانفیگ انتخاب‌شده | `python -m week2_hw02 freeze --variant hybrid_reranked` |
| ساختن شواهد در `evidence/` | `python -m week2_hw02 evaluate` |
| بازسازی معیارها از روی شواهد | `python -m week2_hw02 score` |

بردارها و امتیازهای ری‌رنکر `data/fixtures/` را تیم دوره یک بار حساب کرده است. هیچ دستوری به شبکه یا مدل زبانی وصل نمی‌شود.

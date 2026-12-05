# ابزارهایی که حدس نمی‌زنند

این پوشه پروژهٔ اولیهٔ تمرین است. شرح کامل کار در صفحهٔ تمرین در کوئرا آمده است.

## نصب

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

برای حالت لایو، پکیج‌های `requirements-live.txt` را هم نصب کنید و فایل `.env.example` را به `.env` کپی کنید.

## دستورها

| کار | دستور |
| :-: | :-: |
| اجرای تست‌های نمونهٔ کوئرا | `python -m unittest -v test.sample_test` |
| اجرای تست‌های خودمان | `python -m unittest discover tests` |
| ساختن `evidence/tool_schemas.json` و `evidence/routing_and_errors.csv` | `python -m src evidence` |
| پیش‌نمایش مقایسهٔ لایو (چیزی فرستاده نمی‌شود) | `python -m src live` |
| مقایسهٔ لایو واقعی (۶ تلاش) | `python -m src live --confirm` |

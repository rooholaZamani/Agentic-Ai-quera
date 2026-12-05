# ایجنتی که می‌داند کجا بایستد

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
| اجرای همهٔ گفت‌وگوهای اسکریپتی و ساختن شواهد | `python -m src suite` |
| دیدن ترِیس یک گفت‌وگو | `python -m src case sc-01` |
| پیش‌نمایش یک اجرای لایو (چیزی فرستاده نمی‌شود) | `python -m src live --case lv-01` |
| اجرای لایو واقعی (حداکثر ۴ تلاش) | `python -m src live --case lv-01 --confirm` |

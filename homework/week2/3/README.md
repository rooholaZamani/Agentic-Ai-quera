# خطای بازیابی یا خطای مدل؟

این پوشه پروژهٔ اولیهٔ تمرین است. شرح کامل کار در صفحهٔ تمرین در کوئرا آمده است.

## نصب

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

برای اجرای لایو، پکیج‌های `requirements-live.txt` را هم نصب کنید و فایل `.env.example` را به `.env` کپی کنید.

## دستورها

- اجرای تست‌های نمونهٔ کوئرا: `python -m unittest -v test.sample_test`
- اجرای تست‌های خودمان: `python -m unittest discover tests`
- ساختن شواهد با ضبط‌های تیم و اجراهای اسکریپتی: `python -m week2_hw03 run`
- دیدن ترِیس یک کیس در یک بازو: `python -m week2_hw03 case rq-d03/retrieved`
- تمرین اجرای رسمی روی شبیه‌ساز درگاه: `python -m week2_hw03 run --simulate --confirm`
- بررسی پیش از لایو، بدون فراخوانی مدل: `python -m week2_hw03 preflight --live`
- یک تلاش از سهمیهٔ مشترک: `python -m week2_hw03 practice rq-d05/retrieved --live --confirm`
- پیش‌نمایش اجرای رسمی، بدون فرستادن چیزی: `python -m week2_hw03 run --live`
- اجرای رسمی لایو: `python -m week2_hw03 run --live --confirm`
- وضعیت، تسویه و پاک کردن شبیه‌ساز: `python -m week2_hw03 gateway status`
- اتصال به دستیار هفتهٔ اول روی فیکسچر آماده: `python -m week2_hw03 handoff`
- ساختن فایل ارسالی: `python -m zipfile -c submission.zip week2_hw03 tests evidence report.md`

پوشهٔ `.week2_hw03/` وضعیت اجرای لایو و اجرای شبیه‌سازی‌شده را در دو پوشهٔ جدا نگه می‌دارد. این پوشه خصوصی است و هیچ‌وقت در فایل ارسالی نمی‌آید.

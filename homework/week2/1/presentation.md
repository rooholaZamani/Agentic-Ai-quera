---
marp: true
theme: default
paginate: true
style: |
  section { direction: rtl; font-size: 25px; }
  table { font-size: 20px; }
  code { direction: ltr; }
---

# ایندکس آیین‌نامه‌هایی که تغییر می‌کنند

تمرین هفته دوم دوره Agentic AI

ارائه‌دهنده: [نام] — تاریخ: [تاریخ]

---

## مسئله و هدف

- آیین‌نامه‌ها بخش‌بندی و نسخه‌بندی می‌شوند و ممکن است اصلاح شوند.
- بازیابی باید منبع دقیق و نسخه معتبر در تاریخ پرسش را نشان دهد.
- دو روش چانک‌سازی را روی پرسش‌های یکسان مقایسه می‌کنیم.

---

## معماری

```text
Corpus → Normalize → Chunk → Metadata + Embedding
       → Vector Store → Date/Scope Filter → Top-5 → Evidence
```

- دو collection مجزا: `fixed_window` و `heading_aware`
- بردارهای آماده: `multilingual-e5-small`؛ بدون فراخوانی شبکه

---

## کارهای پیاده‌سازی‌شده

- **نرمال‌سازی:** ي/ك→ی/ک، ارقام فارسی و عربی→لاتین، نیم‌فاصله→فاصله، حذف اعراب/کشیده/علامت جهت، lowercase؛ متن اصلی دست‌نخورده.
- **چانک:** `fixed_windows` (۱۹۲/۳۲) و `heading_aware_chunks` (پاراگراف ← جمله ← تکه ۱۶۰تایی)؛ آفست، `spans` و آیدی پایدار.
- **متادیتا و ایمپورت:** ۱۶ فیلد اجباری، `validate_metadata` سخت‌گیر، `import_documents` با وضعیت‌های `new / new_version / corrected / unchanged`.
- **مقایسه:** `compare_recipes` → ۱۶ ردیف (۸ پروب × ۲ روش) در `chunk_comparison.csv`.

---

## دو روش چانک

| روش | ایده | نتیجه مشاهده‌شده |
| --- | --- | --- |
| Fixed window | پنجره توکنی با هم‌پوشانی | `rq-d21`: شاهد شکسته (`0/1`, `evidence_split=yes`)؛ `rq-d05`, `rq-d06`: ۶۴ توکن تکراری |
| Heading-aware | حفظ مرز بخش‌ها و شکستن بخش طولانی | `rq-d21`: `1/1`؛ ۷ از ۸ پروب بدون توکن تکراری |

تنظیمات: اندازه ۱۹۲ و هم‌پوشانی ۳۲ توکن. هر دو روش در همه پروب‌ها جز `rq-d21` پوشش کامل دارند.

---

## اصلاح در برابر نسخه جدید

- `R22-ACCESS@1` (اصلاح): `corrected`؛ heading_aware: added=2، removed=3؛ چانک‌های کهنه همان نسخه حذف شدند.
- `CP-EQUIP@2` (نسخه تازه): `new_version`؛ heading_aware: added=3، removed=0؛ `CP-EQUIP@1` و `@2` هر دو در ایندکس می‌مانند.
- بعد از آپدیت: fixed_window ۲۴←۲۵ و heading_aware ۶۶←۶۸ چانک.
- اعتبار زمانی: `effective_from <= as_of < effective_until`؛ فقط فیلتر تاریخ تعیین می‌کند کدام نسخه برگردد.

---

## نتایج و شواهد

- manifest پایه: ۱۶ سند، ۱۹ نسخه، ۶۵ بخش؛ fixed_window = ۲۴ و heading_aware = ۶۶ چانک.
- مدل: `multilingual-e5-small` (dim ۳۸۴)، توکنایزر `qbc14-words-1`.
- مزیت heading_aware: شاهد کامل در یک چانک (`rq-d21`) و بدون تکرار (`rq-d01`, `rq-d02`).
- محدودیت fixed_window: شکستن شاهد (`rq-d21`) و تکرار ۳۲–۶۴ توکن (`rq-d01`, `rq-d05`).
- evidence از اسناد پایه ساخته می‌شود؛ لاگ آپدیت جداست.

---

## آزمون و جمع‌بندی

- تست‌های نمونه: ۵ از ۵ قبول. `discover tests`: ۲۱ تست OK (۶ تست Chroma بدون `chromadb` رد شد). `check-inputs` بدون تفاوت.
- تست‌های شخصی (`tests/test_mine.py`): جمله بسیار بلند، اصلاحِ کوچک‌کننده، متادیتای نامعتبر؛ هر سه قبول.
- چالش: دقت مرز چانک‌ها؛ یک توکن اختلاف باعث `EmbeddingCacheMiss` می‌شود.
- محدودیت: نتایج فقط برای ۸ پروب توسعه است، نه لزوماً همه پرسش‌ها.

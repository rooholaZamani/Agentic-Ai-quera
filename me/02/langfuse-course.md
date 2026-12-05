---
marp: true
theme: default
paginate: true
lang: fa
style: |
  @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
  section {
    direction: rtl;
    text-align: right;
    font-family: 'Vazirmatn', Tahoma, sans-serif;
    font-size: 26px;
    line-height: 1.7;
    background: #ffffff;
    color: #1f2937;
    padding: 50px 70px;
  }
  h1 { color: #be123c; font-size: 1.6em; }
  h2 { color: #be123c; border-bottom: 3px solid #fb7185; padding-bottom: 6px; }
  h3 { color: #9f1239; }
  strong { color: #b45309; }
  ul, ol { padding-right: 1.2em; padding-left: 0; }
  pre, code {
    direction: ltr;
    text-align: left;
    font-family: 'Fira Code', Consolas, monospace;
  }
  pre { font-size: 0.62em; line-height: 1.45; border-radius: 10px; }
  code { background: #fff1f2; color: #9f1239; padding: 0 6px; border-radius: 4px; }
  pre code { background: transparent; color: inherit; padding: 0; }
  table { direction: rtl; font-size: 0.75em; margin: 0 auto; }
  th { background: #be123c; color: #fff; }
  blockquote { border-right: 5px solid #fb7185; border-left: none; background: #fff1f2; padding: 8px 18px; }
  section.lead { text-align: center; justify-content: center; background: linear-gradient(135deg,#9f1239,#e11d48); color: #fff; }
  section.lead h1, section.lead h2 { color: #fff; border: none; }
  section.lead strong { color: #fde68a; }
  section.part { text-align: center; justify-content: center; background: #4c0519; color: #fff; }
  section.part h1 { color: #fda4af; font-size: 2em; }
  section.exercise { background: #fffbeb; }
  section.exercise h2 { color: #b45309; border-bottom-color: #f59e0b; }
  section.exercise h3 { color: #92400e; }
  section.exercise blockquote { background: #fef3c7; border-right-color: #f59e0b; }
  section.day { text-align: center; justify-content: center; background: linear-gradient(135deg,#1e3a8a,#3b82f6); color: #fff; }
  section.day h1, section.day h2 { color: #fff; border: none; }
  section.endsession { text-align: center; justify-content: center; background: linear-gradient(135deg,#7c2d12,#ea580c); color: #fff; font-size: 24px; }
  section.endsession h1, section.endsession h2 { color: #fff; border: none; }
  section.endsession strong { color: #fde68a; }
  section.endsession ul { display: inline-block; text-align: right; }
  section.small { font-size: 22px; }
  section.small pre { font-size: 0.55em; }
  footer { direction: ltr; }
footer: 'Langfuse Course'
---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🪢 آموزش کامل Langfuse
## مشاهده‌پذیری، ارزیابی و مدیریت پرامپت برای اپلیکیشن‌های LLM

Tracing • Prompt Management • Datasets • Evaluation • Self-hosting

---

## مسیر این دوره

| بخش | موضوع | سطح |
|---|---|---|
| ۱ | مقدمه و مفاهیم | مبتدی |
| ۲ | Tracing با SDK | مبتدی |
| ۳ | Integration ها (OpenAI، LangChain، LangGraph) | مبتدی |
| ۴ | Session، User، Score و تحلیل | متوسط |
| ۵ | Prompt Management | متوسط |
| ۶ | Dataset و Experiment | متوسط |
| ۷ | Evaluation (LLM-as-a-Judge، Online، Human) | پیشرفته |
| ۸ | Self-hosting | پیشرفته |
| ۹ | Production و مهاجرت | پیشرفته |

---

## برنامه بوت‌کمپ (۲ روز)

| روز اول: Observability | روز دوم: Evaluation و Production |
|---|---|
| بخش ۱: مقدمه و مفاهیم | بخش ۶: Dataset و Experiment |
| بخش ۲: Tracing با SDK | بخش ۷: Evaluation |
| بخش ۳: Integration ها | بخش ۸: Self-hosting |
| بخش ۴: Session، User، Score | بخش ۹: Production |
| بخش ۵: Prompt Management | 🏁 پروژه نهایی (Capstone) |

🧪 بعد از هر بخش: **اسلاید تمرین** و **اسلاید راه‌حل**

---

## جدول جلسه‌ها

| جلسه | محتوا | تمرین |
|---|---|---|
| **روز اول** | | |
| ۱ | بخش ۱ و ۲: مفاهیم و Tracing | تمرین ۱ |
| ۲ | بخش ۳: Integration ها | تمرین ۲ |
| ۳ | بخش ۴: Session، User، Score | تمرین ۳ |
| ۴ | بخش ۵: Prompt Management | تمرین ۴ |
| **روز دوم** | | |
| ۵ | بخش ۶: Dataset و Experiment | تمرین ۵ |
| ۶ | بخش ۷: Evaluation | تمرین ۶ |
| ۷ | بخش ۸: Self-hosting | تمرین ۷ |
| ۸ | بخش ۹: Production | تمرین ۸ |
| ۹ | 🏁 پروژه نهایی | Capstone |

---

## قوانین کارگاه

- هر مفهوم: **۱۰ دقیقه توضیح ← ۲۰ دقیقه تمرین**
- لپ‌تاپ آماده و API Key فعال داشته باشید
- اول خودتان تلاش کنید، بعد اسلاید راه‌حل را ببینید
- بعد از هر تمرین، **حتماً UI لنگ‌فیوز را باز کنید** و نتیجه را ببینید؛ نیمی از یادگیری آنجاست
- کدها را **تایپ کنید**، کپی نکنید 🙂

---

## پیش‌نیازها

- پایتون پایه و آشنایی با LLM API (ترجیحاً OpenAI)
- آشنایی مقدماتی با LangChain (دوره قبل)
- حساب رایگان **Langfuse Cloud** (برای جلسه ۱ تا ۶)
- **Docker** نصب‌شده (برای جلسه ۷)
- یک API Key برای مدل زبانی

> کد این دوره برای **Python SDK نسخه ۵** (مبتنی بر OpenTelemetry) نوشته شده است.

---

<!-- _class: part -->

# بخش ۱
## مقدمه و مفاهیم

---

## چرا Observability برای LLM؟

اپلیکیشن‌های LLM با نرم‌افزار سنتی فرق دارند:

- خروجی **غیرقطعی** است؛ یک ورودی، چند خروجی
- هر درخواست چند مرحله دارد: بازیابی، مدل، ابزار، مدل دوباره
- **هزینه** و **تأخیر** مستقیم به توکن‌ها وابسته است
- «خطا» اغلب استثنا (exception) نیست؛ **جواب بد** است
- تغییر کوچک در پرامپت می‌تواند کیفیت را عوض کند

> بدون Trace، دیباگ یک Agent مثل دیباگ جعبه سیاه است.

---

## Langfuse چیست؟

**پلتفرم متن‌باز مهندسی LLM**

- 🔍 **Tracing**: ثبت کامل هر اجرا (ورودی، خروجی، هزینه، تأخیر)
- 📝 **Prompt Management**: نسخه‌بندی و استقرار پرامپت بدون دیپلوی کد
- 🧪 **Evaluation**: LLM-as-a-Judge، امتیازدهی انسانی و کدی
- 🗂 **Datasets و Experiments**: تست قبل از استقرار
- 🛝 **Playground** و **Metrics**
- ☁️ ابر مدیریت‌شده یا **self-host** روی زیرساخت خودتان

---

## چرخه مهندسی LLM

```
   ┌──────────── Tracing ◄───────────┐
   ▼                                 │
 مشاهده مشکل ► Dataset ► Experiment ► Prompt جدید
                              │
                         Evaluation ► استقرار ►┘
```

۱. در Production ردیابی کن ← ۲. نمونه‌های بد را به Dataset ببر
۳. نسخه جدید را آزمایش کن ← ۴. ارزیابی کن ← ۵. مستقر کن ← تکرار

---

## مقایسه سریع با LangSmith

| | Langfuse | LangSmith |
|---|---|---|
| مدل | متن‌باز، self-host ممکن | محصول LangChain Inc |
| وابستگی به فریمورک | مستقل از فریمورک | یکپارچگی عمیق با LangChain/LangGraph |
| Tracing، Eval، Prompt | ✅ | ✅ |
| پروتکل | OpenTelemetry-based SDK | SDK اختصاصی + OTEL |

> هر دو خوب‌اند. انتخاب بر اساس نیاز به **self-host**، **مستقل‌بودن از فریمورک** و **اکوسیستم فعلی** شما است.

---

## مدل داده Langfuse

| مفهوم | توضیح |
|---|---|
| **Trace** | یک اجرای کامل (یک درخواست کاربر) |
| **Observation** | هر مرحله داخل Trace (درخت تو در تو) |
| **Session** | گروهی از Trace ها (یک گفتگوی چندنوبتی) |
| **Score** | نتیجه ارزیابی روی Trace، Observation یا Session |
| **Dataset** | مجموعه ورودی/خروجی مورد انتظار برای تست |
| **Prompt** | الگوی نسخه‌دار با label |

---

## درخت Trace

```
Trace: support-chat  (user=u42, session=s7)
 ├─ retrieve-docs        [span]        120ms
 ├─ answer-generation    [generation]  1.8s   gpt-4o-mini
 │     input: 1,240 tokens • output: 180 tokens • $0.0004
 └─ safety-check         [span]        90ms
```

هر Observation: ورودی، خروجی، زمان، metadata، (و برای generation) مدل، توکن و هزینه

---

## انواع Observation

- **span**: یک مرحله عمومی
- **generation**: فراخوانی مدل (مدل، توکن، هزینه)
- **event**: رویداد لحظه‌ای
- انواع تخصصی‌تر برای خوانایی بهتر: `agent`، `tool`، `chain`، `retriever`، `embedding`، `evaluator`، `guardrail`

```python
@observe(name="web-search", as_type="tool")
def search(q: str): ...
```

---

## ویژگی‌های سطح Trace

| ویژگی | کاربرد |
|---|---|
| `user_id` | تحلیل رفتار و هزینه هر کاربر |
| `session_id` | گروه‌بندی گفتگو |
| `tags` | فیلتر (مثلاً `rag`، `beta`) |
| `metadata` | داده دلخواه (کلید و مقدار) |
| `version` | نسخه اپلیکیشن |
| `environment` | `dev` / `staging` / `production` |

---

## نسخه‌ها: Cloud، Self-host، SDK

- **Langfuse Cloud**: مدیریت‌شده، سریع‌ترین شروع
- **Self-host**: همان محصول روی زیرساخت شما
- **Python SDK v5** به **سرور Langfuse v4** نیاز دارد
- Self-host: نسخه سرور **۴.۵۹.۰ یا بالاتر**
- روی سرور قدیمی‌تر (v3)، APIهای `legacy` را استفاده کنید

> قبل از شروع، نسخه SDK و نسخه سرور را با هم تطبیق دهید.

---

## SDK چگونه کار می‌کند؟

- بر پایه **OpenTelemetry** (استاندارد صنعتی)
- رویدادها **غیرهمزمان و دسته‌ای** ارسال می‌شوند ← تأخیر تقریباً صفر
- `Trace` به‌صورت ضمنی با اولین Observation ریشه ساخته می‌شود
- کتابخانه‌های دارای OTEL هم می‌توانند به همین Trace اضافه شوند
- اگر Langfuse در دسترس نباشد، **اپلیکیشن شما از کار نمی‌افتد**

---

## نصب و کلیدها

```bash
pip install langfuse python-dotenv
```

```bash
# .env
LANGFUSE_PUBLIC_KEY="pk-lf-..."
LANGFUSE_SECRET_KEY="sk-lf-..."
LANGFUSE_BASE_URL="https://cloud.langfuse.com"   # EU
# منطقه US و غیره: آدرس دیگر  |  self-host: http://localhost:3000
```

مراحل: ثبت‌نام ← ساخت **Project** ← **Settings ← API Keys**

> ⚠️ SDK خودش فایل `.env` را نمی‌خواند؛ از `load_dotenv()` استفاده کنید.

---

## کلاینت و بررسی اتصال

```python
from dotenv import load_dotenv
load_dotenv()

from langfuse import get_client

langfuse = get_client()          # singleton، از env می‌خواند

if langfuse.auth_check():
    print("✅ Langfuse آماده است")
```

- `get_client()` در همه ماژول‌ها همان نمونه را برمی‌گرداند
- `auth_check()` کلیدها و آدرس را بررسی می‌کند (برای تست؛ در Production لازم نیست)

---

## اولین Trace

```python
from langfuse import get_client
langfuse = get_client()

with langfuse.start_as_current_observation(
    as_type="span", name="hello-trace"
) as span:
    span.update(input="سلام", output="سلام! Langfuse فعال است")

langfuse.flush()      # در اسکریپت‌های کوتاه ضروری است
```

حالا در UI: **Tracing ← Traces** ← روی Trace کلیک کنید

---

<!-- _class: part -->

# بخش ۲
## Tracing با SDK

---

## سه روش Instrumentation

| روش | مناسب |
|---|---|
| `@observe` | توابع خودتان (ساده‌ترین) |
| `start_as_current_observation` | کنترل دقیق در بلوک `with` |
| Integration ها | OpenAI، LangChain و ... (خودکار) |

هر سه را می‌توان **با هم** در یک Trace ترکیب کرد.

---

## دکوراتور @observe

```python
from langfuse import observe

@observe()
def process(data, parameter):
    return {"processed": data, "status": "ok"}

@observe(name="llm-call", as_type="generation")
async def call_llm(prompt: str):
    return "LLM response"
```

- ورودی و خروجی تابع خودکار ثبت می‌شود
- روی توابع **sync** و **async** کار می‌کند

---

## توابع تو در تو = درخت Trace

```python
@observe()
def retrieve(query: str) -> list[str]:
    return ["doc-1", "doc-2"]

@observe(as_type="generation", name="llm")
def generate(prompt: str) -> str:
    return "..."

@observe(name="answer-question")
def answer(question: str) -> str:
    docs = retrieve(question)
    return generate(f"{question}\n{docs}")

answer("Langfuse چیست؟")
```

> `answer` ریشه است؛ `retrieve` و `generate` فرزندان خودکار آن‌اند، حتی اگر در ماژول دیگری باشند.

---

## کنترل ثبت ورودی/خروجی

```python
@observe(capture_input=False, capture_output=False)
def handle_secret(token: str):
    ...
```

- برای داده حساس یا خیلی بزرگ
- کنترل سراسری: متغیر محیطی
  `LANGFUSE_OBSERVE_DECORATOR_IO_CAPTURE_ENABLED`

> ورودی/خروجی بزرگ، سربار ایجاد می‌کند.

---

## Context Manager

```python
with langfuse.start_as_current_observation(
    as_type="span",
    name="user-request-pipeline",
    input={"user_query": "یک جوک بگو"},
) as root:

    # هر Observation داخل این بلوک، فرزند root است
    with langfuse.start_as_current_observation(
        as_type="generation", name="llm-response", model="gpt-4o-mini"
    ) as gen:
        gen.update(output="...")
```

بلوک که بسته شود، Observation **خودکار** تمام می‌شود.

---

## ثبت Generation دستی

```python
with langfuse.start_as_current_observation(
    as_type="generation",
    name="joke-generation",
    model="gpt-4o-mini",
    input=[{"role": "user", "content": query}],
) as generation:
    joke = call_my_model(query)
    generation.update(
        output=joke,
        usage_details={"input_tokens": 10, "output_tokens": 25},
    )
```

- با `model` و `usage_details`، **هزینه** برای مدل‌های شناخته‌شده محاسبه می‌شود
- مدل ناشناخته؟ قیمت را در تنظیمات **Models** تعریف کنید

---

## به‌روزرسانی Observation

```python
# ۱) اگر ارجاع دارید
span.update(metadata={"step": "done"}, output=result)

# ۲) Observation فعلی (بدون ارجاع)
langfuse.update_current_span(metadata={"step1_complete": True})
langfuse.update_current_generation(output="...", usage_details={...})
```

> ورودی/خروجی کل Trace را روی **Observation ریشه** با `.update()` بگذارید.

---

## propagate_attributes

```python
from langfuse import get_client, propagate_attributes

with propagate_attributes(
    user_id="user_123",
    session_id="session_abc",
    tags=["support", "beta"],
    metadata={"plan": "free"},
    version="1.0",
    trace_name="support-chat",
):
    answer("سؤال کاربر")      # همه Observation ها این ویژگی‌ها را می‌گیرند
```

- جایگزین `update_current_trace` نسخه‌های قدیمی
- **بیرونی‌ترین** سطح درخواست را داخل آن بگذارید

---

## محدودیت‌های مقادیر propagate

| ویژگی | قانون |
|---|---|
| `user_id` / `session_id` | رشته، حداکثر ۲۰۰ کاراکتر |
| `metadata` | `dict[str, str]`، هر مقدار ≤ ۲۰۰ کاراکتر |
| مقدار طولانی‌تر | حذف + هشدار در لاگ |
| مقدار غیررشته‌ای در metadata | به رشته تبدیل می‌شود |

> `user_id` را **ناشناس‌شده** (مثل ID داخلی) بفرستید، نه ایمیل.

---

## Environment، Release و Version

```bash
export LANGFUSE_TRACING_ENVIRONMENT="staging"
export LANGFUSE_RELEASE="2026-12-01-abc123"
```

```python
# یا برای هر درخواست
with propagate_attributes(environment="staging", version="1.2"):
    ...
```

- در UI با `environment` فیلتر کنید تا داده dev با production قاطی نشود
- `version` را به هر استقرار گره بزنید تا مقایسه کیفیت بین نسخه‌ها ممکن شود

---

## فیلتر Span های ارسالی

از نسخه جدید، به‌صورت پیش‌فرض فقط این‌ها ارسال می‌شوند:
- Span های خود Langfuse
- Span های دارای ویژگی `gen_ai.*`
- Span های کتابخانه‌های LLM شناخته‌شده

```python
from langfuse import Langfuse

# رفتار قدیمی: همه Span ها
Langfuse(should_export_span=lambda span: True)
```

> اگر Span های HTTP یا دیتابیس را در Trace نمی‌بینید، دلیلش همین فیلتر است.

---

## Flush در برنامه‌های کوتاه‌عمر

```python
langfuse.flush()
```

- ارسال **غیرهمزمان** است؛ اگر برنامه زود تمام شود، رویدادها گم می‌شوند
- ضروری برای: اسکریپت، Cron، AWS Lambda، تست‌ها، CI
- سرور بلندمدت (FastAPI): معمولاً لازم نیست

---

## اشتباهات رایج Tracing

| مشکل | علت و راه‌حل |
|---|---|
| Trace نمی‌آید | `flush()` نزده‌اید یا کلید/آدرس اشتباه است (`auth_check`) |
| `.env` اثر نمی‌کند | `load_dotenv()` قبل از `get_client()` |
| Span های HTTP نیست | فیلتر پیش‌فرض ← `should_export_span` |
| metadata ناقص | محدودیت ۲۰۰ کاراکتر / غیر رشته |
| تنظیمات جدید اعمال نشد | نمونه‌ای با همان `public_key` قبلاً ساخته شده و آرگومان‌های جدید نادیده گرفته می‌شود |

---

<!-- _class: exercise -->

## 🧪 تمرین ۱: اولین Trace چندمرحله‌ای

**هدف:** ساخت یک خط لوله «شبه‌RAG» و دیدن درخت آن در UI

1. حساب Langfuse Cloud بسازید و کلیدها را در `.env` بگذارید
2. سه تابع با `@observe` بنویسید: `retrieve`، `generate` (از نوع generation)، `answer`
3. در `retrieve` با `time.sleep` تأخیر شبیه‌سازی کنید
4. در `generate` مدل و `usage_details` را دستی ثبت کنید
5. اجرا کنید و در UI درخت، زمان‌ها و ورودی/خروجی را بررسی کنید
6. یک بار `capture_input=False` بگذارید و تفاوت را ببینید

> **چالش:** خطایی (`raise`) در `retrieve` بیندازید. Trace چه نشان می‌دهد؟
> **چالش ۲:** با `propagate_attributes` یک `user_id` و `tags` اضافه کنید و در UI فیلتر کنید.

⏱ ۳۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۱

```python
import time
from dotenv import load_dotenv
load_dotenv()
from langfuse import get_client, observe, propagate_attributes

langfuse = get_client()

@observe(as_type="retriever")
def retrieve(q: str) -> list[str]:
    time.sleep(0.4)
    return ["Langfuse یک پلتفرم متن‌باز است.", "Trace ها درخت Observation دارند."]

@observe(as_type="generation", name="fake-llm")
def generate(prompt: str) -> str:
    langfuse.update_current_generation(
        model="gpt-4o-mini",
        usage_details={"input_tokens": len(prompt) // 4, "output_tokens": 20},
    )
    time.sleep(0.8)
    return "Langfuse پلتفرم متن‌باز مهندسی LLM است."

@observe(name="answer-question")
def answer(q: str) -> str:
    docs = retrieve(q)
    return generate(f"{q}\n{docs}")

with propagate_attributes(user_id="student-1", tags=["lab1"]):
    print(answer("Langfuse چیست؟"))

langfuse.flush()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۱

**پوشش دادیم:**
- چرا LLM Observability و Langfuse چیست
- Trace، Observation، Session، Score
- نصب، کلیدها، `get_client`
- `@observe`، Context Manager، `propagate_attributes`

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Integration ها (OpenAI، LangChain، LangGraph)

---

<!-- _class: part -->

# بخش ۳
## Integration ها

---

## کدام Integration؟

| ابزار شما | راه اتصال |
|---|---|
| OpenAI SDK | جایگزین مستقیم: `from langfuse.openai import openai` |
| LangChain / LangGraph | `CallbackHandler` |
| Anthropic و سایر ارائه‌دهندگان | OpenTelemetry Instrumentor |
| کد خودتان | `@observe` |
| سرویس دیگر با OTEL | ارسال OTLP به Langfuse |

---

## OpenAI: جایگزین مستقیم

```python
# قبلاً: import openai
from langfuse.openai import openai

result = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "تو یک ماشین‌حساب دقیق هستی."},
        {"role": "user", "content": "1 + 1 = "},
    ],
    name="test-chat",              # نام Observation در Langfuse
    metadata={
        "langfuse_session_id": "session_123",
        "langfuse_user_id": "user_456",
        "langfuse_tags": ["calculator"],
    },
)
```

فقط **یک خط import** عوض شد؛ مدل، توکن، هزینه و تأخیر خودکار ثبت می‌شود.

---

## OpenAI: استریم و Async

```python
from langfuse.openai import openai

client = openai.OpenAI()

stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "حالت چطوره؟"}],
    stream=True,
    stream_options={"include_usage": True},   # برای ثبت توکن در استریم
)
for chunk in stream:
    ...
```

```python
from langfuse.openai import AsyncOpenAI, AsyncAzureOpenAI
```

> در استریم، `include_usage` را روشن کنید وگرنه توکن/هزینه ثبت نمی‌شود.

---

## LangChain: CallbackHandler

```python
from langfuse.langchain import CallbackHandler

langfuse_handler = CallbackHandler()

result = chain.invoke(
    {"topic": "گربه‌ها"},
    config={"callbacks": [langfuse_handler]},
)
```

- هر مرحله زنجیره (prompt، model، parser، retriever، tool) یک Observation می‌شود
- روی `invoke`، `stream`، `batch` و `ainvoke` کار می‌کند

---

## تنظیم user/session در LangChain

**روش ۱: metadata در config**

```python
chain.invoke(
    {"topic": "گربه‌ها"},
    config={
        "callbacks": [langfuse_handler],
        "metadata": {
            "langfuse_user_id": "user-5678",
            "langfuse_session_id": "session-1234",
            "langfuse_tags": ["tag-1", "tag-2"],
        },
    },
)
```

---

## تنظیم user/session در LangChain (۲)

**روش ۲: Span والد + propagate_attributes** (توصیه‌شده؛ همه چیز یک Trace می‌شود)

```python
from langfuse import get_client, propagate_attributes
from langfuse.langchain import CallbackHandler

langfuse = get_client()
handler = CallbackHandler()

with langfuse.start_as_current_observation(as_type="span", name="my-request"):
    with propagate_attributes(user_id="user-5678", session_id="session-1234"):
        result = chain.invoke(
            {"topic": "گربه‌ها"},
            config={"callbacks": [handler]},
        )
```

---

## LangGraph و create_agent

```python
from langchain.agents import create_agent
from langfuse.langchain import CallbackHandler

handler = CallbackHandler()

def add_numbers(a: int, b: int) -> int:
    """دو عدد را جمع می‌کند."""
    return a + b

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[add_numbers],
    system_prompt="تو یک مدرس ریاضی هستی و از ابزار استفاده می‌کنی.",
)

agent.invoke(
    {"messages": [{"role": "user", "content": "۴۲ + ۵۸ چند می‌شود؟"}]},
    config={"callbacks": [handler]},
)
```

در Trace: هر فراخوانی مدل و هر ابزار یک Observation جداست.

---

## ترکیب چند روش در یک Trace

```python
@observe(name="support-flow")
def support(question: str):
    docs = retrieve(question)                        # @observe
    r = openai.chat.completions.create(...)          # openai drop-in
    check = guard_chain.invoke(                      # LangChain
        {"text": r.choices[0].message.content},
        config={"callbacks": [handler]},
    )
    return r, check
```

همه زیر یک ریشه `support-flow` قرار می‌گیرند.

---

## سایر ارائه‌دهندگان با OpenTelemetry

```bash
pip install opentelemetry-instrumentation-anthropic
```

```python
from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor

AnthropicInstrumentor().instrument()   # یک بار در شروع برنامه
# از این به بعد هر فراخوانی Anthropic یک generation در Trace می‌شود
```

- همین الگو برای کتابخانه‌های دیگر دارای OTEL
- Langfuse یک **اندپوینت OTLP** هم دارد؛ سرویس‌های غیرپایتونی می‌توانند مستقیم Trace بفرستند

---

## Public API

- همه چیز (Trace، Score، Prompt، Dataset) از طریق **REST API** هم در دسترس است
- مناسب برای: گزارش‌گیری، اتصال به BI، خودکارسازی، مهاجرت داده
- SDK یک wrapper روی همین API است (`langfuse.api...`)

> برای گزارش‌های تحلیلی، از **Metrics API** و داشبوردها شروع کنید، نه خروجی‌گرفتن همه Trace ها.

---

<!-- _class: exercise -->

## 🧪 تمرین ۲: اتصال OpenAI و LangChain

**هدف:** دیدن یک درخواست با دو روش مختلف در Langfuse

1. با `from langfuse.openai import openai` یک پرسش ساده بپرسید (با `name="openai-direct"`)
2. همان را با یک زنجیره LangChain و `CallbackHandler` بپرسید
3. هر دو را زیر **یک Span والد** و با `propagate_attributes` (user، session، tags) اجرا کنید
4. در UI مقایسه کنید: نام Observation ها، توکن‌ها، هزینه، تأخیر
5. یک پرسش با **استریم** و `include_usage` اجرا کنید

> **چالش:** یک Agent با دو ابزار (از دوره قبل) را با `CallbackHandler` ردیابی کنید. چند فراخوانی مدل انجام شد؟
> **چالش ۲:** ابزار را عمداً خطا بدهید و ببینید Trace چطور آن را نشان می‌دهد.

⏱ ۴۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۲

```python
from dotenv import load_dotenv
load_dotenv()
from langfuse import get_client, propagate_attributes
from langfuse.openai import openai
from langfuse.langchain import CallbackHandler
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

langfuse = get_client()
handler = CallbackHandler()
model = init_chat_model("openai:gpt-4o-mini")
chain = (ChatPromptTemplate.from_template("یک جمله درباره {topic} بنویس")
         | model | StrOutputParser())

with langfuse.start_as_current_observation(as_type="span", name="compare-integrations"):
    with propagate_attributes(user_id="student-1", session_id="lab-2", tags=["lab2"]):
        r1 = openai.chat.completions.create(
            model="gpt-4o-mini", name="openai-direct",
            messages=[{"role": "user", "content": "یک جمله درباره گربه بنویس"}],
        )
        r2 = chain.invoke({"topic": "گربه"}, config={"callbacks": [handler]})

print(r1.choices[0].message.content, "|", r2)
langfuse.flush()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۲

**پوشش دادیم:**
- OpenAI drop-in (استریم و async)
- LangChain `CallbackHandler`، LangGraph و `create_agent`
- ترکیب روش‌ها در یک Trace
- OpenTelemetry برای سایر ارائه‌دهندگان

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Session، User، Score و تحلیل

---

<!-- _class: part -->

# بخش ۴
## Session، User، Score و تحلیل

---

## Session: گفتگوی چندنوبتی

```python
with propagate_attributes(session_id="chat-2026-12-03-u42"):
    answer_turn_1(...)

# بعداً، در درخواست بعدی همان کاربر
with propagate_attributes(session_id="chat-2026-12-03-u42"):
    answer_turn_2(...)
```

- در UI: **Sessions** ← همه نوبت‌ها به‌ترتیب، مثل یک چت
- مناسب برای تحلیل کیفیت **کل گفتگو** (نه فقط یک پاسخ)
- شناسه ≤ ۲۰۰ کاراکتر

---

## User و تحلیل هزینه

- با `user_id` در UI: **Users** ← هزینه، تعداد Trace و فعالیت هر کاربر
- کاربردها:
  - کاربران پرمصرف و کنترل هزینه
  - بازتولید مشکل گزارش‌شده یک کاربر
  - تحلیل رفتار بر اساس پلن

> برای حریم خصوصی، شناسه داخلی (UUID) بفرستید، نه ایمیل یا نام.

---

## هزینه و توکن

- برای مدل‌های شناخته‌شده، هزینه از روی `usage_details` **خودکار** محاسبه می‌شود
- مدل شخصی یا قیمت متفاوت؟ در **Settings ← Models** قیمت تعریف کنید
- می‌توانید هزینه را مستقیم هم بفرستید (`cost_details`)
- در UI: هزینه به تفکیک مدل، کاربر، Trace، Tag و نسخه

> اگر هزینه صفر است: معمولاً `model` یا `usage_details` ارسال نشده است (یا در استریم `include_usage` خاموش است).

---

## داشبوردها و Metrics

شاخص‌های آماده:
- حجم Trace، هزینه، توکن
- تأخیر (میانگین، p95)
- مقایسه مدل‌ها
- توزیع **Score** ها
- فیلتر: `environment`، `tags`، `user_id`، `version`، `name`

```
چند سؤال مهم:
• کدام مرحله Trace کندترین است؟
• کدام کاربران بیشترین هزینه را دارند؟
• نسخه 1.3 نسبت به 1.2 بهتر شد؟
```

---

## Score چیست؟

**Score = قالب یکپارچه همه نتایج ارزیابی**

| نوع | مقدار | مثال |
|---|---|---|
| `NUMERIC` | عدد | `correctness = 0.9` |
| `CATEGORICAL` | رشته | `tone = "formal"` |
| `BOOLEAN` | ۰ یا ۱ | `helpful = 1` |
| `TEXT` | متن (۱ تا ۵۰۰ کاراکتر) | یادداشت بازبین |

منبع Score: **انسان** (UI)، **LLM Judge**، **کد**، **بازخورد کاربر نهایی**

---

## Score از کد: create_score

```python
langfuse.create_score(
    name="correctness",
    value=0.9,
    trace_id="trace_id_here",
    observation_id="observation_id_here",   # اختیاری
    data_type="NUMERIC",                    # اختیاری، قابل استنتاج
    comment="از نظر واقعی درست است",
)
```

Score سطح **Session**:

```python
langfuse.create_score(
    name="session_quality", value=0.85,
    session_id="session_id_here", data_type="NUMERIC",
)
```

---

## انواع دیگر Score

```python
# دسته‌ای
langfuse.create_score(name="accuracy", value="partially correct",
                      trace_id=tid, data_type="CATEGORICAL")

# بولین: data_type را حتماً بدهید
langfuse.create_score(name="helpfulness", value=0,
                      trace_id=tid, data_type="BOOLEAN",
                      comment="پاسخ نادرست")

# متنی
langfuse.create_score(name="reviewer_notes",
                      value="مفید بود ولی می‌توانست کوتاه‌تر باشد",
                      trace_id=tid, data_type="TEXT")
```

> ⚠️ برای BOOLEAN اگر `data_type` ندهید، مقدار عددی NUMERIC حساب می‌شود.

---

## Score داخل Context

```python
with langfuse.start_as_current_observation(as_type="span", name="my-op") as span:
    # روی Observation فعلی
    span.score(name="correctness", value=0.9, data_type="NUMERIC")

    # روی کل Trace
    span.score_trace(name="overall_quality", value=0.95, data_type="NUMERIC")

# بدون ارجاع
langfuse.score_current_span(name="correctness", value=0.9, data_type="NUMERIC")
langfuse.score_current_trace(name="overall_quality", value=0.95, data_type="NUMERIC")
```

---

## بازخورد کاربر (👍/👎)

```python
@observe(name="chat-turn")
def chat_turn(question: str):
    answer = generate(question)
    return answer, langfuse.get_current_trace_id()   # ID را به کلاینت بدهید

# بعداً، وقتی کاربر دکمه را زد (مثلاً در endpoint /feedback)
langfuse.create_score(
    trace_id=trace_id,
    name="user_feedback",
    value=1,                    # 1 = 👍 ، 0 = 👎
    data_type="BOOLEAN",
    score_id=f"fb-{trace_id}",  # کلید idempotency: ارسال دوباره، به‌روزرسانی می‌کند
)
```

---

## استفاده از Score ها

- فیلتر Trace های **بد** (`user_feedback = 0`) ← بررسی علت
- افزودن Trace های بد به **Dataset** (بخش ۶)
- مقایسه میانگین Score بین `version` ها
- هشدار و پایش روند کیفیت (از Metrics API یا داشبورد)

> Score بدون عمل، فقط عدد است؛ حلقه را ببندید: **Score ← Dataset ← Experiment ← بهبود**

---

<!-- _class: exercise -->

## 🧪 تمرین ۳: چت‌بات با Session و بازخورد

**هدف:** یک چت‌بات سه‌نوبتی با ردیابی کامل و Score

1. یک تابع `chat_turn(user_id, session_id, question)` با `@observe` بنویسید
2. `propagate_attributes` را **بیرون** تابع، در محل فراخوانی بگذارید
3. سه نوبت پشت‌سرهم با یک `session_id` اجرا کنید
4. در هر نوبت یک Score کدی بسازید: `answer_short` (BOOLEAN: آیا کمتر از ۶۰۰ کاراکتر است؟)
5. برای نوبت دوم بازخورد 👎 و برای سوم 👍 ثبت کنید
6. در UI: **Sessions**، Users، فیلتر Score ها و هزینه کاربر را ببینید

> **چالش:** با `tags=["beta"]` و `version="1.1"` دو دسته Trace بسازید و در داشبورد مقایسه کنید.
> **چالش ۲:** Score از نوع CATEGORICAL با نام `tone` (formal/casual) اضافه کنید.

⏱ ۴۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۳

```python
from dotenv import load_dotenv
load_dotenv()
from langfuse import get_client, observe, propagate_attributes
from langfuse.openai import openai

langfuse = get_client()

@observe(name="chat-turn")
def chat_turn(question: str):
    r = openai.chat.completions.create(
        model="gpt-4o-mini", name="answer",
        messages=[{"role": "user", "content": question}],
    )
    answer = r.choices[0].message.content
    langfuse.score_current_trace(
        name="answer_short", value=1 if len(answer) < 600 else 0,
        data_type="BOOLEAN",
    )
    return answer, langfuse.get_current_trace_id()

trace_ids = []
for q in ["سلام", "Langfuse چیست؟", "مزایای Self-host؟"]:
    with propagate_attributes(user_id="student-1", session_id="lab3-chat",
                              tags=["lab3"]):
        trace_ids.append(chat_turn(q)[1])

for tid, val in zip(trace_ids[1:], [0, 1]):
    langfuse.create_score(trace_id=tid, name="user_feedback", value=val,
                          data_type="BOOLEAN", score_id=f"fb-{tid}")
langfuse.flush()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۳

**پوشش دادیم:**
- Session و User و تحلیل هزینه
- داشبورد و Metrics
- Score: انواع، ثبت از کد، بازخورد کاربر
- ایده «بستن حلقه» از Score تا بهبود

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** Prompt Management

---

<!-- _class: part -->

# بخش ۵
## Prompt Management

---

## چرا پرامپت را بیرون از کد نگه داریم؟

| پرامپت داخل کد | پرامپت در Langfuse |
|---|---|
| تغییر = دیپلوی مجدد | تغییر آنی، بدون دیپلوی |
| فقط برنامه‌نویس ویرایش می‌کند | تیم محصول/دامنه هم می‌تواند |
| تاریخچه در Git پراکنده | **نسخه‌بندی** و مقایسه |
| بی‌ارتباط با Trace | هر Trace به **نسخه پرامپت** لینک می‌شود |
| مقایسه کیفیت سخت | Metrics به تفکیک نسخه |

---

## ساخت پرامپت (Text)

```python
langfuse.create_prompt(
    name="movie-critic",
    type="text",
    prompt="به‌عنوان یک منتقد {{criticlevel}} فیلم، درباره {{movie}} نظرت چیست؟",
    labels=["production"],      # اختیاری: مستقیم به production
)
```

- متغیرها با `{{name}}` (آکولاد دوتایی)
- ساخت پرامپت با **نام تکراری** = ساخت **نسخه جدید**

---

## ساخت پرامپت (Chat)

```python
langfuse.create_prompt(
    name="movie-critic-chat",
    type="chat",
    prompt=[
        {"role": "system", "content": "تو یک منتقد {{criticlevel}} فیلم هستی."},
        {"role": "user", "content": "درباره {{movie}} نظرت چیست؟"},
    ],
    labels=["production"],
    config={"model": "gpt-4o-mini", "temperature": 0.2},   # تنظیمات همراه پرامپت
)
```

- `config`: پارامترهای مدل را کنار پرامپت نگه دارید و با آن نسخه‌بندی کنید

---

## دریافت و Compile

```python
# به‌صورت پیش‌فرض نسخه production
prompt = langfuse.get_prompt("movie-critic")
text = prompt.compile(criticlevel="خبره", movie="Dune 2")

chat_prompt = langfuse.get_prompt("movie-critic-chat", type="chat")
messages = chat_prompt.compile(criticlevel="خبره", movie="Dune 2")

# استفاده با OpenAI
openai.chat.completions.create(
    model=chat_prompt.config.get("model", "gpt-4o-mini"),
    messages=messages,
)
```

---

## Version و Label

```
 نسخه 1 ──► نسخه 2 ──► نسخه 3
   │          │          │
 [old]   [production]  [staging, latest]
```

- هر ساخت = **نسخه جدید** (تغییرناپذیر)
- **Label** = اشاره‌گر متحرک به یک نسخه
- `production`: پیش‌فرض `get_prompt`
- `latest`: آخرین نسخه
- برچسب‌های دلخواه: `staging`، `experiment-b` ...

---

## دریافت با Label یا Version

```python
langfuse.get_prompt("movie-critic", version=1)
langfuse.get_prompt("movie-critic", label="staging")
langfuse.get_prompt("movie-critic", label="latest")
```

⚠️ نکته‌ها:
- اگر نسخه‌ای آن label را نداشته باشد: **404** (به `production` برنمی‌گردد)
- هم `label` و هم `version` دادن: خطای **400**

---

## تغییر Label (استقرار و Rollback)

```python
langfuse.update_prompt(
    name="movie-critic",
    version=3,
    new_labels=["production"],     # از این لحظه نسخه 3 production است
)
```

- **Rollback**: label `production` را به نسخه قبلی برگردانید
- در UI هم با دکمه **Add label** ممکن است
- بدون دیپلوی کد، ظرف چند ثانیه (به‌اضافه TTL کش)

---

## کش در SDK

- پیش‌فرض: **۶۰ ثانیه** کش (در حافظه)
- فراخوانی‌های بعدی بدون درخواست شبکه جواب می‌دهند
- کش قدیمی؟ **همان لحظه برمی‌گردد** و در پس‌زمینه تازه می‌شود

```python
langfuse.get_prompt("movie-critic", cache_ttl_seconds=300)   # ۵ دقیقه

# بدون کش + آخرین نسخه (محیط توسعه)
langfuse.get_prompt("movie-critic", cache_ttl_seconds=0, label="latest")
```

---

## دسترس‌پذیری تضمین‌شده

اگر API در دسترس نباشد و کش خالی باشد؟

1. **پیش‌واکشی** (Prefetch) پرامپت‌ها هنگام راه‌اندازی برنامه
2. تعریف **fallback**:

```python
prompt = langfuse.get_prompt(
    "movie-critic",
    fallback="به‌عنوان منتقد، درباره {{movie}} نظر بده.",
)
# برای chat: fallback = لیست پیام‌ها و type="chat"
```

> اگر از fallback استفاده شود، لینک به نسخه پرامپت در Trace ساخته **نمی‌شود**.

---

## لینک پرامپت به Trace

```python
# ۱) Context Manager
with langfuse.start_as_current_observation(
    as_type="generation", name="movie-generation",
    model="gpt-4o-mini", prompt=prompt,
) as generation:
    ...

# ۲) @observe
@observe(as_type="generation")
def gen():
    langfuse.update_current_generation(prompt=prompt)

# ۳) OpenAI drop-in
openai.chat.completions.create(model="gpt-4o-mini", messages=[...],
                               langfuse_prompt=prompt)
```

نتیجه: در UI برای هر نسخه، **هزینه، تأخیر و Score** را جدا ببینید.

---

## پرامپت Langfuse در LangChain

```python
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

# Chat
lf_prompt = langfuse.get_prompt("movie-critic-chat", type="chat")
lc_prompt = ChatPromptTemplate.from_messages(lf_prompt.get_langchain_prompt())

# Text با لینک به Trace
lf_text = langfuse.get_prompt("movie-critic")
lc_text = PromptTemplate.from_template(
    lf_text.get_langchain_prompt(),
    metadata={"langfuse_prompt": lf_text},     # فقط روی PromptTemplate
)
```

- `get_langchain_prompt()` سینتکس `{{var}}` را به `{var}` تبدیل می‌کند

---

## جریان کار پیشنهادی (Prompt CI/CD)

```
ویرایش پرامپت ──► نسخه جدید (label: staging)
        │
        ▼
Experiment روی Dataset ◄── Evaluator ها
        │
   بهتر از production؟
     ├─ بله ► label=production
     └─ خیر ► ویرایش مجدد
```

- بدون دیپلوی کد، اما **با تست خودکار**
- آزمایش پرامپت از UI (Playground و Prompt Experiments) هم ممکن است

---

## بهترین شیوه‌ها

1. نام پرامپت‌ها را **قاعده‌مند** کنید (`support/system`، `rag/answer`)
2. هر تغییر معنادار = نسخه جدید؛ ویرایش در جا وجود ندارد
3. در کد همیشه با **label** بخوانید، نه شماره نسخه
4. `cache_ttl_seconds=0` فقط در dev
5. همیشه **fallback** برای مسیرهای حیاتی
6. هر پرامپت را به Trace **لینک** کنید
7. قبل از `production` با Experiment بسنجید

---

<!-- _class: exercise -->

## 🧪 تمرین ۴: مدیریت پرامپت «پشتیبان فروشگاه»

**هدف:** نسخه‌بندی، استقرار و لینک به Trace

1. یک پرامپت `chat` با نام `support-bot` بسازید (متغیرها: `company`، `tone`)
2. با `config` مدل و دما را کنار آن نگه دارید
3. نسخه ۲ را با لحن متفاوت بسازید و فقط label `staging` بدهید
4. در کد با `label="staging"` بخوانید، `compile` کنید و با `langfuse_prompt` به generation لینک کنید
5. در UI برای هر دو نسخه Trace بسازید و **Metrics به تفکیک نسخه** را ببینید
6. نسخه ۲ را به `production` ببرید و سپس **Rollback** کنید

> **چالش:** `fallback` تعریف کنید، سپس آدرس Langfuse را عمداً اشتباه بدهید. چه می‌شود؟
> **چالش ۲:** پرامپت را در LangChain با `get_langchain_prompt` و `metadata` استفاده کنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۴

```python
from langfuse import get_client
from langfuse.openai import openai
langfuse = get_client()

langfuse.create_prompt(
    name="support-bot", type="chat", labels=["production"],
    prompt=[{"role": "system", "content": "تو پشتیبان {{company}} هستی. لحن: {{tone}}."},
            {"role": "user", "content": "{{question}}"}],
    config={"model": "gpt-4o-mini", "temperature": 0.2},
)
langfuse.create_prompt(               # نسخه ۲
    name="support-bot", type="chat", labels=["staging"],
    prompt=[{"role": "system", "content": "تو پشتیبان {{company}} هستی. خیلی کوتاه و خودمانی جواب بده. لحن: {{tone}}."},
            {"role": "user", "content": "{{question}}"}],
    config={"model": "gpt-4o-mini", "temperature": 0.7},
)

prompt = langfuse.get_prompt("support-bot", type="chat", label="staging",
                             fallback=[{"role": "system", "content": "پشتیبان باش."}])
msgs = prompt.compile(company="دیجی‌شاپ", tone="دوستانه", question="مرجوعی چطوره؟")
r = openai.chat.completions.create(
    model=prompt.config["model"], messages=msgs,
    temperature=prompt.config["temperature"],
    name="support-answer", langfuse_prompt=prompt,
)

# استقرار و Rollback
langfuse.update_prompt(name="support-bot", version=2, new_labels=["production"])
langfuse.update_prompt(name="support-bot", version=1, new_labels=["production"])
langfuse.flush()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۴

**پوشش دادیم:**
- ساخت پرامپت Text/Chat، متغیرها و `config`
- Version، Label، استقرار و Rollback
- کش، Prefetch و Fallback
- لینک پرامپت به Trace و LangChain

**جلسه بعد (روز دوم):** Dataset و Experiment

---

<!-- _class: day -->
<!-- _paginate: false -->

# 🌙 پایان روز اول

**امروز یاد گرفتیم:** Tracing ← Integration ← Session و Score ← Prompt Management

📝 **تکلیف شب (اختیاری):** یکی از پروژه‌های خودتان (یا تمرین Agent دوره LangChain) را با Langfuse ردیابی کنید و در UI یک مشکل واقعی (کندی، هزینه یا خطا) پیدا کنید

---

<!-- _class: day -->
<!-- _paginate: false -->

# ☀️ شروع روز دوم

**مرور سریع روز اول** (۱۰ دقیقه)

- تفاوت Trace، Observation و Session؟
- چرا `propagate_attributes` بیرونی‌ترین سطح را می‌گیرد؟
- چرا `flush()` مهم است؟
- Label `production` چه می‌کند و Rollback چطور انجام می‌شود؟

**امروز:** Dataset ← Evaluation ← Self-host ← Production ← پروژه نهایی

---

<!-- _class: part -->

# بخش ۶
## Dataset و Experiment

---

## آفلاین در برابر آنلاین

| | Offline (Experiment) | Online |
|---|---|---|
| داده | Dataset ثابت | Trace های واقعی Production |
| زمان | **قبل** از استقرار | **بعد** از استقرار |
| هدف | مقایسه نسخه‌ها، جلوگیری از افت کیفیت | پایش و کشف مشکل جدید |
| مرجع پاسخ | معمولاً دارد | معمولاً ندارد |

> هر دو لازم‌اند و یکدیگر را تغذیه می‌کنند.

---

## Dataset چیست؟

مجموعه‌ای از **Item** ها:

| فیلد | توضیح |
|---|---|
| `input` | ورودی (متن یا دیکشنری) |
| `expected_output` | پاسخ مرجع (اختیاری) |
| `metadata` | دسته، سختی، منبع و ... |

نحوه ساخت:
- از **UI** یا CSV
- از **کد**
- از **Trace های Production** (دکمه Add to dataset)

---

## ساخت Dataset از کد

```python
langfuse.create_dataset(
    name="capital-quiz",
    description="سؤال‌های پایتخت کشورها",
)

for q, a in [("پایتخت فرانسه؟", "پاریس"),
             ("پایتخت ژاپن؟", "توکیو"),
             ("پایتخت ایتالیا؟", "رم")]:
    langfuse.create_dataset_item(
        dataset_name="capital-quiz",
        input={"question": q},
        expected_output=a,
        metadata={"difficulty": "easy"},
    )
```

---

## طراحی Dataset خوب

- **۳۰ تا ۱۰۰ نمونه** برای شروع کافی است
- پوشش **حالت‌های لبه**: ورودی خالی، طولانی، فارسی/انگلیسی، سؤال بی‌پاسخ
- شامل **شکست‌های واقعی Production** (بزرگ‌ترین منبع ارزش)
- برچسب `metadata` برای تحلیل بر اساس دسته
- Dataset را **نسخه‌گذاری** و مرتب به‌روز کنید
- نمونه‌های «نباید جواب بدهد» را فراموش نکنید

---

## Experiment چیست؟

```
Dataset ──► [ Task ] ──► خروجی ──► [ Evaluator ها ] ──► Score ها
                                                │
                                     مقایسه Run ها در UI
```

- **Task**: تابعی که ورودی را می‌گیرد و خروجی می‌دهد (اپلیکیشن شما)
- **Evaluator**: خروجی را نمره می‌دهد
- **Run**: یک اجرای کامل Task روی همه Item ها

---

## اجرای Experiment روی داده محلی

```python
def my_task(*, item, **kwargs):
    # برای داده محلی item دیکشنری است
    question = item["input"]
    r = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": question}],
    )
    return r.choices[0].message.content

local_data = [
    {"input": "پایتخت فرانسه؟", "expected_output": "پاریس"},
    {"input": "پایتخت ژاپن؟",   "expected_output": "توکیو"},
]

result = langfuse.run_experiment(
    name="Geography Quiz", data=local_data, task=my_task,
)
print(result.format())
```

---

## اجرا روی Dataset ذخیره‌شده

```python
dataset = langfuse.get_dataset("capital-quiz")

def my_task(*, item, **kwargs):
    question = item.input["question"]       # برای Dataset: ویژگی، نه کلید
    ...

result = dataset.run_experiment(
    name="gpt-4o-mini / prompt v1",
    task=my_task,
)
print(result.format())
```

- هر اجرا در UI زیر **Datasets ← Runs** ثبت و قابل مقایسه است
- هر Item یک Trace کامل دارد (می‌توانید وارد جزئیات شوید)

---

## نکته: item محلی یا Dataset

| منبع | دسترسی به ورودی |
|---|---|
| داده محلی (`data=[...]`) | `item["input"]` |
| Dataset ذخیره‌شده | `item.input` |

برای Task های مشترک:

```python
def get_input(item):
    return item["input"] if isinstance(item, dict) else item.input
```

---

## Evaluator سطح Item

```python
from langfuse import Evaluation

def contains_answer(*, input, output, expected_output, metadata, **kwargs):
    ok = expected_output in output
    return Evaluation(
        name="contains_answer",
        value=1.0 if ok else 0.0,
        comment="پاسخ صحیح یافت شد" if ok else "پاسخ صحیح نبود",
    )

result = dataset.run_experiment(
    name="v1", task=my_task,
    evaluators=[contains_answer],
)
```

- چند Evaluator را هم‌زمان بدهید
- هر `Evaluation` یک **Score** روی همان Trace می‌شود

---

## Evaluator سطح Run

نتیجه **کل Run** (نه یک Item):

```python
def average_accuracy(*, item_results, **kwargs):
    vals = [e.value for r in item_results
            for e in r.evaluations if e.name == "contains_answer"]
    return Evaluation(name="avg_accuracy", value=sum(vals) / len(vals))

result = dataset.run_experiment(
    name="v1", task=my_task,
    evaluators=[contains_answer],
    run_evaluators=[average_accuracy],
)
```

مناسب: میانگین، درصد موفقیت، p95 تأخیر، آزمون‌های آماری ساده

---

## مقایسه Run ها

```python
for name, system_prompt in {
    "v1-plain":   "پاسخ بده.",
    "v2-concise": "فقط نام شهر را، بدون توضیح، بنویس.",
}.items():
    dataset.run_experiment(
        name=name,
        task=make_task(system_prompt),
        evaluators=[contains_answer],
    )
```

در UI: **Datasets ← capital-quiz ← Compare**
- میانگین Score ها، هزینه، تأخیر کنار هم
- رفتن روی Item هایی که بدتر شدند

---

## Task با Agent و RAG

```python
def agent_task(*, item, **kwargs):
    q = item.input["question"]            # Dataset ذخیره‌شده
    r = agent.invoke({"messages": [{"role": "user", "content": q}]},
                     config={"callbacks": [CallbackHandler()]})
    return r["messages"][-1].content
```

- Task می‌تواند هر چیزی باشد: Agent، زنجیره RAG، LangGraph
- همه مراحل داخلی هم در Trace هر Item ثبت می‌شوند

---

## انتخاب Evaluator مناسب

| نوع | مثال | مزیت | عیب |
|---|---|---|---|
| **قطعی** | تطابق، regex، JSON معتبر | ارزان، پایدار | سطحی |
| **LLM Judge** | کیفیت، لحن، وفاداری | انعطاف‌پذیر | هزینه، سوگیری |
| **انسانی** | بازبینی کارشناس | دقیق‌ترین | کند و گران |

> **قانون:** با قطعی شروع کنید، با Judge گسترش دهید، با انسان کالیبره کنید.

---

<!-- _class: exercise -->

## 🧪 تمرین ۵: مقایسه دو پرامپت با Experiment

**هدف:** ساخت Dataset و تصمیم‌گیری داده‌محور

1. یک Dataset با **۱۰ پرسش‌وپاسخ** (دامنه دلخواه؛ مثلاً سؤال‌های فروشگاه) بسازید
2. حداقل ۲ مورد «لبه» (ورودی نامربوط یا بی‌پاسخ) اضافه کنید
3. Task بنویسید که با یک `system_prompt` قابل تنظیم، از OpenAI جواب بگیرد
4. Evaluator قطعی بنویسید (`contains_answer` یا طول پاسخ)
5. **دو پرامپت** را اجرا و در UI مقایسه کنید
6. تصمیم بگیرید کدام بهتر است و **چرا** (امتیاز، هزینه، تأخیر)

> **چالش:** Evaluator سطح Run برای میانگین دقت اضافه کنید.
> **چالش ۲:** یک Trace واقعی از تمرین ۳ را در UI به Dataset اضافه کنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۵

```python
from langfuse import get_client, Evaluation
from langfuse.openai import openai
langfuse = get_client()
NAME = "capital-quiz"

langfuse.create_dataset(name=NAME)
for q, a in [("پایتخت فرانسه؟", "پاریس"), ("پایتخت ژاپن؟", "توکیو"),
             ("پایتخت ایتالیا؟", "رم"), ("پایتخت مصر؟", "قاهره")]:
    langfuse.create_dataset_item(dataset_name=NAME, input={"question": q}, expected_output=a)

def make_task(system_prompt):
    def task(*, item, **kwargs):
        r = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system_prompt},
                      {"role": "user", "content": item.input["question"]}])
        return r.choices[0].message.content
    return task

def contains_answer(*, input, output, expected_output, **kwargs):
    ok = expected_output in output
    return Evaluation(name="contains_answer", value=1.0 if ok else 0.0)

dataset = langfuse.get_dataset(NAME)
for name, sp in {"v1-plain": "پاسخ بده.",
                 "v2-concise": "فقط نام شهر را بنویس."}.items():
    res = dataset.run_experiment(name=name, task=make_task(sp),
                                 evaluators=[contains_answer])
    print(res.format())
langfuse.flush()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۵

**پوشش دادیم:**
- Offline در برابر Online
- ساخت Dataset و طراحی نمونه‌ها
- `run_experiment` روی داده محلی و Dataset
- Evaluator سطح Item و Run، مقایسه Run ها

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Evaluation (LLM-as-a-Judge، Online، انسانی)

---

<!-- _class: part -->

# بخش ۷
## Evaluation

---

## روش‌های ارزیابی

| روش | چه زمانی |
|---|---|
| **کد (قطعی)** | قالب، طول، کلیدواژه، JSON، تطابق |
| **LLM-as-a-Judge** | کیفیت، لحن، مفید بودن، وفاداری به منبع |
| **Evaluator با خروجی مدل‌شده** | طبقه‌بندی، rubric، yes/no |
| **انسانی (Annotation)** | ساخت ground truth، موارد حساس |
| **بازخورد کاربر** | 👍/👎 واقعی |

همه نتایج = **Score** (قابل فیلتر و داشبورد)

---

## LLM-as-a-Judge

یک LLM، خروجی را بر اساس **معیار شما** نمره می‌دهد:

```
ورودی + خروجی (+ پاسخ مرجع) + Rubric ──► Judge ──► نمره + دلیل
```

مناسب برای ویژگی‌های ذهنی: **لحن**، **مفید بودن**، **صحت**، **ایمنی**

⚠️ سوگیری‌های شناخته‌شده:
- ترجیح پاسخ **طولانی‌تر**
- ترجیح **اولین گزینه** (در مقایسه دوتایی)
- ترجیح خروجی هم‌خانواده خود Judge

---

## Judge خوب بنویسیم

1. معیار **واحد و مشخص** (نه «کیفیت کلی»)
2. **مقیاس کوچک** با توضیح هر سطح (۱ تا ۵ یا Pass/Fail)
3. **دلیل** را قبل یا همراه نمره بخواهید
4. `temperature=0`
5. ۲ تا ۳ **مثال** (few-shot) بدهید
6. با ۲۰ تا ۵۰ نمونه **انسانی کالیبره** کنید و توافق را بسنجید
7. مدل Judge را ثابت نگه دارید تا نمره‌ها قابل مقایسه بمانند

---

## Judge در کد (Evaluator)

```python
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langfuse import Evaluation

class Verdict(BaseModel):
    score: int = Field(ge=1, le=5, description="۱ بد، ۵ عالی")
    reason: str

judge = init_chat_model("openai:gpt-4o-mini", temperature=0) \
            .with_structured_output(Verdict)

def helpfulness_judge(*, input, output, expected_output, **kwargs):
    v = judge.invoke(
        "پاسخ را از نظر مفید بودن و دقت نمره بده.\n"
        f"سؤال: {input}\nپاسخ: {output}\nپاسخ مرجع: {expected_output}"
    )
    return Evaluation(name="helpfulness", value=v.score, comment=v.reason)

dataset.run_experiment(name="v2", task=my_task,
                       evaluators=[contains_answer, helpfulness_judge])
```

---

## LLM-as-a-Judge مدیریت‌شده (UI)

در Langfuse بدون کد:
1. **Evaluators** ← ساخت Evaluator جدید
2. انتخاب **مدل** (اتصال به API Key ارائه‌دهنده)
3. نوشتن/انتخاب **قالب Judge** با متغیرها
4. **نگاشت متغیرها** به فیلدهای Trace (`input`، `output` ...)
5. تعیین **فیلتر** (کدام Trace ها) و **نرخ نمونه‌برداری**
6. اجرا روی Trace های **جدید** و/یا Run های Dataset

خروجی: Score با دلیل، روی همان Trace

---

## ارزیابی آنلاین (Production)

```
Trace واقعی ──► قانون: «Trace های production با tag=support»
                 ──► نمونه‌برداری ۱۰٪
                 ──► Evaluator ──► Score روی Trace
```

- **Online**: روی داده زنده، برای کشف مشکلات ناشناخته
- **Batch**: اعمال Evaluator روی Trace های تاریخی انتخاب‌شده
- نمونه‌برداری، هزینه Judge را کنترل می‌کند
- مواردی که بد شدند ← **به Dataset اضافه** شوند

---

## Annotation Queue (انسانی)

- صف بازبینی ساخت‌یافته برای کارشناسان
- ارسال Trace های **مشکوک** (Score پایین، بازخورد 👎) به صف
- کارشناس با **Score Config** (مثلاً ۱ تا ۵ یا دسته‌ها) نمره می‌دهد
- خروجی: **ground truth** برای Dataset و **کالیبره‌کردن Judge**

> انسان را برای مواردی نگه دارید که اشتباه گران است.

---

## ارزیابی RAG

| لایه | سؤال | معیار |
|---|---|---|
| **Retrieval** | تکه درست پیدا شد؟ | Recall، Hit-rate |
| **Generation** | فقط از زمینه گفت؟ | **Faithfulness** |
| **پاسخ** | به سؤال جواب داد؟ | **Answer relevance** |

- Retriever را با `as_type="retriever"` ردیابی کنید تا زمینه در Trace دیده شود
- Faithfulness را با Judge که **زمینه + پاسخ** را می‌بیند بسنجید

---

## ارزیابی Agent

- **نتیجه نهایی**: آیا کار درست انجام شد؟
- **مسیر (Trajectory)**: ابزار درست، ترتیب درست، بدون گام اضافی؟
- **کارایی**: تعداد فراخوانی مدل، هزینه، تأخیر
- **ایمنی**: آیا ابزار خطرناک بدون تأیید صدا زده شد؟

در Trace هر Agent، دنباله ابزارها دیده می‌شود؛ با Evaluator کدی می‌توانید «ابزار X حتماً صدا زده شود» را بررسی کنید.

---

## Experiment در CI/CD

```python
import sys
scores = []

def accuracy(*, input, output, expected_output, **kwargs):
    v = 1.0 if expected_output in output else 0.0
    scores.append(v)
    return Evaluation(name="accuracy", value=v)

dataset.run_experiment(name=f"ci-{COMMIT_SHA}", task=my_task,
                       evaluators=[accuracy])

avg = sum(scores) / len(scores)
print(f"accuracy = {avg:.2f}")
sys.exit(0 if avg >= 0.85 else 1)     # شکست = Pipeline قرمز
```

---

## حلقه بازخورد کامل

```
 Production ──► Online Eval / 👎 کاربر
      ▲                 │
      │                 ▼
  استقرار ◄── Experiment ◄── Dataset (نمونه بد اضافه می‌شود)
      ▲                 │
      └── Prompt v+1 ◄──┘
```

**این حلقه، مهم‌ترین دستاورد Langfuse است.**

---

<!-- _class: exercise small -->

## 🧪 تمرین ۶: Judge در کد و در UI

**هدف:** ساخت دو نوع ارزیابی و مقایسه آن‌ها

**بخش الف: Judge در کد**
1. Evaluator با Pydantic و `with_structured_output` برای معیار «مفید بودن» بنویسید
2. روی Dataset تمرین ۵ اجرا کنید و **دلیل** Judge را در UI بخوانید

**بخش ب: Judge در UI**
3. یک LLM-as-a-Judge مدیریت‌شده برای معیار «لحن مؤدبانه» بسازید
4. روی Trace های تمرین ۳ (با tag `lab3`) و با نمونه‌برداری ۱۰۰٪ اعمال کنید

**بخش ج: انسانی**
5. ۵ Trace را به **Annotation Queue** بفرستید و دستی نمره دهید؛ با Judge مقایسه کنید

> **چالش:** در کجا Judge و انسان اختلاف دارند؟ Rubric را چطور اصلاح می‌کنید؟

⏱ ۶۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۶ (بخش الف)

```python
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langfuse import get_client, Evaluation

langfuse = get_client()

class Verdict(BaseModel):
    score: int = Field(ge=1, le=5)
    reason: str

judge = init_chat_model("openai:gpt-4o-mini", temperature=0).with_structured_output(Verdict)

RUBRIC = """معیار: مفید بودن.
1 = بی‌ربط یا غلط | 3 = نیمه‌کامل | 5 = دقیق، کامل و کوتاه.
اول دلیل بنویس، سپس نمره بده."""

def helpfulness(*, input, output, expected_output, **kwargs):
    v = judge.invoke(f"{RUBRIC}\n\nسؤال: {input}\nپاسخ: {output}\nمرجع: {expected_output}")
    return Evaluation(name="helpfulness", value=v.score, comment=v.reason)

dataset = langfuse.get_dataset("capital-quiz")
res = dataset.run_experiment(
    name="v2-concise+judge", task=make_task("فقط نام شهر را بنویس."),
    evaluators=[contains_answer, helpfulness],
)
print(res.format())
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۶

**پوشش دادیم:**
- روش‌های ارزیابی: کد، LLM Judge، انسان
- Judge در کد و Judge مدیریت‌شده در UI
- ارزیابی آنلاین، Annotation Queue
- ارزیابی RAG و Agent، شرط CI/CD

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** Self-hosting

---

<!-- _class: part -->

# بخش ۸
## Self-hosting

---

## چرا Self-host؟

✅ داده‌ها از زیرساخت شما بیرون نمی‌روند
✅ الزامات انطباق (Compliance) و اقامت داده
✅ اتصال به شبکه خصوصی/VPC، حتی بدون اینترنت
✅ کنترل کامل نگهداری و ارتقا

⚠️ در عوض: **شما** مسئول دسترس‌پذیری، پشتیبان‌گیری، مقیاس و ارتقا هستید.

> اگر چنین الزامی ندارید، **Langfuse Cloud** ساده‌ترین مسیر است.

---

## معماری

| جزء | نقش |
|---|---|
| **Langfuse Web** | UI و API؛ دریافت Trace ها |
| **Langfuse Worker** | پردازش ناهمگام رویدادها |
| **PostgreSQL** | داده تراکنشی (کاربران، پروژه‌ها، پرامپت‌ها) |
| **ClickHouse** | Trace، Observation و Score (کوئری تحلیلی) |
| **Redis / Valkey** | کش (کلید API، پرامپت) و صف Job |
| **S3 / Blob** | ذخیره رویدادهای ورودی، رسانه، خروجی‌های بزرگ |

---

## مسیر داده

```
SDK ──► Web ──► S3 (ذخیره رویداد خام)
                 │
                 ▼
            Redis (صف ارجاع)
                 │
                 ▼
             Worker ──► ClickHouse (تحلیلی)
                    └─► PostgreSQL (تراکنشی)
```

- ذخیره اولیه در S3 یعنی **حتی اگر Worker کند شود، رویدادی گم نمی‌شود**
- Worker را جداگانه **مقیاس دهید**

---

## روش‌های استقرار

| روش | کاربرد |
|---|---|
| **Docker Compose** | محلی و آزمایشی؛ یک VM بدون HA، مقیاس‌پذیری و پشتیبان |
| **Kubernetes (Helm)** | **Production** |
| **AWS / Azure / GCP** | راهنمای رسمی تیم Langfuse |
| Render / Railway | پشتیبانی جامعه، به‌صورت best-effort |

> Docker Compose را برای Production استفاده نکنید.

---

## راه‌اندازی محلی با Docker Compose

```bash
git clone https://github.com/langfuse/langfuse.git
cd langfuse

# ۱) اسکریپت «Create the secrets» از راهنمای رسمی را اجرا کنید
#    (مقادیر CHANGEME را با رمزهای تصادفی پر می‌کند)

docker compose up -d
```

```bash
curl -sf http://localhost:3000/api/public/health
docker compose ps
```

- راه‌اندازی اولیه **۲ تا ۳ دقیقه** طول می‌کشد
- آدرس: `http://localhost:3000`
- **ورود پیش‌فرض وجود ندارد**: روی **Sign up** بزنید و اولین کاربر را بسازید

---

## رمزهایی که باید عوض شوند

- `POSTGRES_PASSWORD` (و `DATABASE_URL`)
- `SALT` و `ENCRYPTION_KEY`
- `NEXTAUTH_SECRET`
- `CLICKHOUSE_PASSWORD`
- `REDIS_AUTH`
- رمز MinIO و کلیدهای S3 مربوط به (event upload، media upload، batch export)

> هرگز مقادیر پیش‌فرض نمونه را در سرور واقعی نگذارید.

---

## اتصال SDK به Self-host

```bash
export LANGFUSE_BASE_URL="http://localhost:3000"
export LANGFUSE_PUBLIC_KEY="pk-lf-..."      # از پروژه‌ای که خودتان ساختید
export LANGFUSE_SECRET_KEY="sk-lf-..."
```

مراحل: Sign up ← ساخت **Organization** ← ساخت **Project** ← **API Keys**

```python
from langfuse import get_client
assert get_client().auth_check()
```

> در نسخه‌های قدیمی‌تر SDK نام متغیر `LANGFUSE_HOST` بود.

---

## Production: چک‌لیست

- Kubernetes/Helm یا Terraform ماژول‌های ابری رسمی
- **ClickHouse، Postgres، S3 مدیریت‌شده** یا HA
- **پشتیبان‌گیری** و آزمون بازیابی
- مقیاس افقی **Web** و **Worker**
- TLS، SSO، RBAC، شبکه خصوصی
- محدودکردن ثبت‌نام آزاد
- پایش خود Langfuse (منابع، صف، فضای دیسک ClickHouse)
- سیاست **نگهداری داده** (Retention)

---

## ارتقا

- نسخه‌ها **semver** با تگ در GitHub
- قبل از ارتقا: **یادداشت انتشار** و راهنمای ارتقا
- مهاجرت‌های پس‌زمینه (Background Migrations) ممکن است ساعت‌ها اجرا شوند
- **همخوانی SDK و سرور:**
  - SDK v5 ← سرور ≥ ۴.۵۹.۰
  - سرور v3 ← از APIهای `legacy` در SDK استفاده کنید

---

<!-- _class: exercise -->

## 🧪 تمرین ۷: راه‌اندازی Langfuse محلی

**هدف:** اجرای کامل نمونه شخصی و ارسال Trace به آن

1. مخزن را کلون و Secrets را بسازید
2. `docker compose up -d` و پایش `docker compose ps`
3. بررسی سلامت: `/api/public/health`
4. Sign up، ساخت Organization و Project و کلیدها
5. SDK را روی `http://localhost:3000` تنظیم و تمرین ۱ را اجرا کنید
6. با `docker compose ps` ببینید چه کانتینرهایی بالا هستند و هر کدام نقش کدام جزء است

> **چالش:** کانتینر `worker` را متوقف کنید، Trace بفرستید و ببینید چه می‌شود؛ سپس راه‌اندازی کنید.
> **چالش ۲:** حجم دیسک را بعد از ۱۰۰۰ Trace نمونه (با حلقه) بررسی کنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۷ (چک‌لیست)

```bash
git clone https://github.com/langfuse/langfuse.git && cd langfuse
# ... اجرای اسکریپت Create the secrets (از راهنمای رسمی) ...
docker compose up -d
docker compose ps
curl -sf http://localhost:3000/api/public/health && echo "OK"
```

```bash
export LANGFUSE_BASE_URL="http://localhost:3000"
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_SECRET_KEY="sk-lf-..."
python lab1.py        # همان کد تمرین ۱
```

**انتظار برای چالش:** Trace ها در S3/Redis می‌مانند و بعد از راه‌اندازی دوباره Worker پردازش و در UI ظاهر می‌شوند. (به همین دلیل، ذخیره اولیه روی S3 است.)

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۷

**پوشش دادیم:**
- چرایی و هزینه Self-host
- معماری: Web، Worker، Postgres، ClickHouse، Redis، S3
- راه‌اندازی با Docker Compose
- چک‌لیست Production و ارتقا

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Production و مهاجرت

---

<!-- _class: part -->

# بخش ۹
## Production و مهاجرت

---

## حریم خصوصی و داده حساس

- ورودی/خروجی شامل **PII** یا راز است؟
  - `capture_input=False` / `capture_output=False`
  - پاک‌سازی (Redaction) **قبل** از ارسال
- `user_id` ناشناس (UUID)
- هیچ‌وقت **کلید API یا توکن** را در metadata یا پرامپت لاگ نکنید
- تعریف سیاست نگهداری داده
- برای الزامات سخت: **Self-host** + شبکه خصوصی

---

## هزینه Observability

- Trace با ورودی/خروجی بزرگ (PDF، تصویر، ابزار پرحجم) = حجم زیاد
- راهکارها:
  - ثبت نکردن ورودی‌های بزرگ
  - فیلتر Span های غیرLLM با `should_export_span`
  - **نمونه‌برداری** برای ترافیک بسیار بالا
  - Judge آنلاین با نرخ نمونه‌برداری پایین
- در Cloud: هزینه بر اساس حجم؛ در Self-host: هزینه زیرساخت

---

## قابلیت اطمینان

- SDK غیرهمزمان است؛ **Langfuse پایین باشد، اپ شما کار می‌کند**
- در سرورلس و Jobهای کوتاه: `flush()` قبل از پایان
- پرامپت‌های حیاتی: **Prefetch + fallback + کش**
- نسخه SDK را **Pin** کنید و ارتقا را تست کنید
- Trace گم‌شده را از طریق `auth_check` و لاگ SDK بررسی کنید

---

## قراردادهای نام‌گذاری

| مورد | پیشنهاد |
|---|---|
| Trace | نام فعل‌محور: `support-chat`، `rag-answer` |
| Observation | نام مرحله: `retrieve`، `rerank`، `generate` |
| Score | `snake_case` ثابت: `answer_correctness` |
| Tag | کوتاه و محدود: `beta`، `rag`، `v2` |
| Prompt | سلسله‌مراتبی: `support/system` |
| Environment | `development` / `staging` / `production` |

---

## چند سرویس (Distributed)

- Trace را می‌توان بین سرویس‌ها ادامه داد (W3C Trace Context)
- `propagate_attributes(..., as_baggage=True)` ویژگی‌ها را از طریق **هدر HTTP** منتقل می‌کند
- ⚠️ این مقادیر در **همه** درخواست‌های خروجی HTTP می‌روند؛ فقط **غیرحساس**ها
- سرویس‌های غیرپایتونی: OpenTelemetry یا SDK مخصوص آن زبان

---

## عیب‌یابی

| مشکل | بررسی |
|---|---|
| هیچ Trace نیست | `auth_check()`، آدرس منطقه، `flush()`، کلید پروژه درست |
| Span های HTTP/DB نیست | `should_export_span` |
| هزینه صفر | `model` و `usage_details` / `include_usage` در استریم |
| user/session خالی | `propagate_attributes` و محدودیت ۲۰۰ کاراکتر |
| لینک پرامپت نیست | استفاده از fallback یا `langfuse_prompt` ارسال نشده |
| 404 پرامپت | label درخواستی روی هیچ نسخه‌ای نیست |
| سرور و SDK ناسازگار | همخوانی نسخه (v5 ↔ سرور ۴.۵۹+) |

---

## مهاجرت از نسخه‌های قدیمی

| قدیمی | جدید |
|---|---|
| `update_current_trace(user_id=..., tags=...)` | `propagate_attributes(user_id=..., tags=...)` |
| `name=` در trace | `trace_name=` |
| `start_span` / `start_generation` | `start_observation(as_type=...)` |
| `start_as_current_span` | `start_as_current_observation(as_type="span")` |
| `item.run(...)` | `dataset.run_experiment(...)` |
| `release=` | متغیر `LANGFUSE_RELEASE` |
| Pydantic v1 | **Pydantic v2** لازم است |

---

## مهاجرت: مثال

```python
# قدیمی
langfuse.update_current_trace(name="trace-name", user_id="u1",
                              session_id="s1", tags=["a"])
for item in dataset.items:
    with item.run(run_name="my-run") as span:
        span.update(output=my_llm(item.input))

# جدید
with propagate_attributes(trace_name="trace-name", user_id="u1",
                          session_id="s1", tags=["a"]):
    result = call_llm("hello")

dataset.run_experiment(name="my-run",
                       task=lambda *, item, **kw: my_llm(item.input))
```

> ورودی/خروجی سطح Trace منسوخ شده؛ روی Observation ریشه `.update()` کنید.

---

## بهترین شیوه‌ها (خلاصه)

1. از روز اول **Tracing** را روشن کنید
2. `user_id`، `session_id`، `version`، `environment` را همیشه بفرستید
3. پرامپت‌ها را در **Langfuse** نگه دارید و به Trace لینک کنید
4. Dataset از **شکست‌های واقعی** بسازید
5. هر تغییر پرامپت/مدل را قبل از Production با **Experiment** بسنجید
6. Judge را با **انسان کالیبره** کنید
7. **Score** بسازید و به **اقدام** تبدیل کنید
8. داده حساس را **ثبت نکنید**
9. نسخه SDK/سرور را **هماهنگ و Pin** کنید

---

<!-- _class: exercise small -->

## 🧪 تمرین ۸: سخت‌سازی و دروازه کیفیت

**هدف:** آماده‌سازی برای Production

1. تابعی که ایمیل/شماره تلفن را از متن حذف می‌کند (Redaction) بنویسید و قبل از ارسال به مدل اعمال کنید
2. `@observe(capture_input=False)` را روی تابع حاوی داده حساس بگذارید
3. `LANGFUSE_TRACING_ENVIRONMENT` را برای دو محیط تنظیم و در UI فیلتر کنید
4. یک **اسکریپت CI** بنویسید که Experiment را اجرا و اگر میانگین دقت زیر **۰٫۸** بود با کد خروج ۱ تمام شود
5. اسکریپت را یک بار با پرامپت خوب (موفق) و یک بار با پرامپت خراب (شکست) اجرا کنید

> **چالش:** نمودار میانگین Score در بازه ۷ روز اخیر را در داشبورد بسازید.
> **چالش ۲:** `should_export_span` را طوری بنویسید که فقط Span های LLM و Langfuse خروجی شوند.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۸

```python
import re, sys
from langfuse import get_client, observe, Evaluation

langfuse = get_client()

def redact(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", text)
    return re.sub(r"\+?\d[\d\s-]{8,}\d", "[PHONE]", text)

@observe(capture_input=False)        # ورودی خام ثبت نمی‌شود
def answer(raw_question: str) -> str:
    safe = redact(raw_question)
    return ask_llm(safe)

scores = []
def accuracy(*, input, output, expected_output, **kwargs):
    v = 1.0 if expected_output in output else 0.0
    scores.append(v)
    return Evaluation(name="accuracy", value=v)

langfuse.get_dataset("capital-quiz").run_experiment(
    name="ci-gate", task=my_task, evaluators=[accuracy])
langfuse.flush()

avg = sum(scores) / len(scores)
print(f"accuracy = {avg:.2f}")
sys.exit(0 if avg >= 0.8 else 1)
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۸

**پوشش دادیم:**
- حریم خصوصی، هزینه و قابلیت اطمینان
- نام‌گذاری، Trace توزیع‌شده، عیب‌یابی
- مهاجرت از نسخه‌های قدیمی
- دروازه کیفیت در CI

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** پروژه نهایی

---

<!-- _class: day -->

# 🏁 پروژه نهایی (Capstone)

**مشاهده‌پذیری و ارزیابی «دستیار پشتیبانی مشتری»**

گروه‌های ۲ تا ۳ نفره • ۹۰ تا ۱۲۰ دقیقه

(می‌توانید Agent پروژه نهایی دوره LangChain را استفاده کنید)

---

<!-- _class: exercise -->

## 🏁 صورت پروژه

یک اپلیکیشن LLM (Agent/RAG پشتیبانی) را **کامل** با Langfuse تجهیز کنید:

1. **Tracing**: همه مراحل (بازیابی، مدل، ابزار) با `user_id`، `session_id`، `version`، `environment`
2. **Prompt Management**: پرامپت سیستم در Langfuse، دو نسخه، label ها و `fallback`
3. **Dataset**: حداقل **۲۰ نمونه** (شامل ۵ مورد لبه/بی‌پاسخ)
4. **Experiment**: مقایسه دو نسخه پرامپت با Evaluator قطعی و **یک Judge**
5. **Score**: بازخورد کاربر (👍/👎) از کد
6. **Online Evaluation**: یک Evaluator مدیریت‌شده روی Trace های جدید
7. **CI Gate**: اسکریپتی که با افت کیفیت شکست می‌خورد
8. **امنیت**: Redaction داده حساس

---

<!-- _class: small -->

## 🏁 معیار ارزیابی پروژه

| معیار | امتیاز |
|---|---|
| Tracing کامل و ساختار Trace | ۱۵ |
| Prompt Management (نسخه، label، لینک) | ۱۵ |
| Dataset (کیفیت و پوشش) | ۱۰ |
| Experiment و مقایسه با تحلیل | ۲۰ |
| Judge و Online Evaluation | ۱۵ |
| Score و بازخورد کاربر | ۵ |
| CI Gate | ۵ |
| امنیت و حریم خصوصی | ۵ |
| ارائه و نتیجه‌گیری | ۱۰ |

> **امتیاز اضافه:** Self-host، Annotation Queue، داشبورد سفارشی، یا بستن حلقه کامل (Trace بد ← Dataset ← بهبود ← اثبات با Experiment)

---

## 🏁 قالب ارائه (۱۰ دقیقه)

۱. معماری و محل Instrumentation (۲ دقیقه)
۲. یک Trace جالب از UI (۲ دقیقه)
۳. نتیجه Experiment: کدام نسخه برنده شد و **چرا**؟ (۳ دقیقه)
۴. یک مشکلی که با Langfuse **کشف** کردید (۲ دقیقه)
۵. گام بعدی شما (۱ دقیقه)

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۹ (پایان پروژه)

- ارائه پروژه هر گروه: ۱۰ دقیقه
- بازخورد و امتیازدهی
- جمع‌بندی و گام‌های بعدی

🎓 **پایان بوت‌کمپ**

---

## منابع یادگیری

- مستندات رسمی: **langfuse.com/docs**
- مرجع API پایتون: **python.reference.langfuse.com**
- مخزن GitHub: `langfuse/langfuse` و `langfuse/langfuse-python`
- راهنماهای Cookbook و Changelog در سایت Langfuse

> API ها سریع تغییر می‌کنند؛ برای جزئیات، نسخه جاری مستندات و Changelog را ببینید.

---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🎓 خلاصه

Trace ← Integration ← Score ← Prompt ← Dataset ← Experiment ← Evaluation ← Production

## سؤال دارید؟


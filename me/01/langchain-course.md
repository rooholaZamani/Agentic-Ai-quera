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
  h1 { color: #0f766e; font-size: 1.6em; }
  h2 { color: #0f766e; border-bottom: 3px solid #14b8a6; padding-bottom: 6px; }
  h3 { color: #115e59; }
  strong { color: #b45309; }
  ul, ol { padding-right: 1.2em; padding-left: 0; }
  pre, code {
    direction: ltr;
    text-align: left;
    font-family: 'Fira Code', Consolas, monospace;
  }
  pre { font-size: 0.62em; line-height: 1.45; border-radius: 10px; }
  code { background: #ecfdf5; color: #065f46; padding: 0 6px; border-radius: 4px; }
  pre code { background: transparent; color: inherit; padding: 0; }
  table { direction: rtl; font-size: 0.75em; margin: 0 auto; }
  th { background: #0f766e; color: #fff; }
  blockquote { border-right: 5px solid #14b8a6; border-left: none; background: #f0fdfa; padding: 8px 18px; }
  section.lead { text-align: center; justify-content: center; background: linear-gradient(135deg,#0f766e,#14b8a6); color: #fff; }
  section.lead h1, section.lead h2 { color: #fff; border: none; }
  section.lead strong { color: #fde68a; }
  section.part { text-align: center; justify-content: center; background: #134e4a; color: #fff; }
  section.part h1 { color: #5eead4; font-size: 2em; }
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
footer: 'LangChain Course'
---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🦜🔗 آموزش کامل LangChain
## از صفر تا پیشرفته

LangChain 1.x • LangGraph • RAG • Agents • LangSmith

---

## مسیر این دوره

| بخش | موضوع | سطح |
|---|---|---|
| ۱ | مقدمه و نصب | مبتدی |
| ۲ | مدل‌ها و پیام‌ها | مبتدی |
| ۳ | پرامپت و خروجی ساختاریافته | مبتدی |
| ۴ | LCEL و Runnable ها | متوسط |
| ۵ | RAG | متوسط |
| ۶ | ابزارها و Agent ها | متوسط |
| ۷ | Middleware و Memory | پیشرفته |
| ۸ | LangGraph | پیشرفته |
| ۹ | Production و LangSmith | پیشرفته |

---

## برنامه بوت‌کمپ (۲ روز)

| روز اول: مبانی تا RAG | روز دوم: Agent تا Production |
|---|---|
| بخش ۱: مقدمه و نصب | بخش ۶: ابزارها و Agent ها |
| بخش ۲: مدل‌ها و پیام‌ها | بخش ۷: Middleware و Memory |
| بخش ۳: پرامپت و Structured Output | بخش ۸: LangGraph |
| بخش ۴: LCEL | بخش ۹: Production و LangSmith |
| بخش ۵: RAG | 🏁 پروژه نهایی (Capstone) |

🧪 بعد از هر بخش: **اسلاید تمرین** (کار عملی) و در موارد کلیدی **اسلاید راه‌حل**

---

## جدول جلسه‌ها

| جلسه | محتوا | تمرین |
|---|---|---|
| **روز اول** | | |
| ۱ | بخش ۱ و ۲: مقدمه، مدل‌ها، پیام‌ها | تمرین ۱ |
| ۲ | بخش ۳: پرامپت و Structured Output | تمرین ۲ |
| ۳ | بخش ۴: LCEL | تمرین ۳ |
| ۴ | بخش ۵: RAG | تمرین ۴ |
| **روز دوم** | | |
| ۵ | بخش ۶: ابزارها و Agent ها | تمرین ۵ |
| ۶ | بخش ۷: حافظه و Middleware | تمرین ۶ |
| ۷ | بخش ۸: LangGraph | تمرین ۷ |
| ۸ | بخش ۹: Production و LangSmith | تمرین ۸ |
| ۹ | 🏁 پروژه نهایی | Capstone |

---

## قوانین کارگاه

- هر مفهوم: **۱۰ دقیقه توضیح ← ۲۰ دقیقه تمرین**
- لپ‌تاپ آماده و API Key فعال داشته باشید
- اول خودتان تلاش کنید، بعد اسلاید راه‌حل را ببینید
- سؤال بپرسید؛ خطا بخشی از یادگیری است
- کدها را **تایپ کنید**، کپی نکنید 🙂

---

## پیش‌نیازها

- پایتون پایه (توابع، کلاس، async)
- آشنایی با `pip` و محیط مجازی (`venv`)
- یک API Key از یکی از ارائه‌دهندگان: OpenAI، Anthropic، Google و ...
- (اختیاری) آشنایی با JSON و Pydantic

> هر مفهوم را با یک مثال کوچک و قابل اجرا یاد می‌گیریم.

---

<!-- _class: part -->

# بخش ۱
## مقدمه و نصب

---

## LangChain چیست؟

**فریمورک متن‌باز برای ساخت اپلیکیشن‌ها و Agent های مبتنی بر LLM**

- یک رابط یکسان برای ده‌ها ارائه‌دهنده مدل
- اتصال مدل به ابزار، داده و حافظه
- ساخت Agent ها با چند خط کد
- پایه‌ی اجرای قابل اعتماد: LangGraph

> مدل زبانی به‌تنهایی فقط متن تولید می‌کند. LangChain آن را به **سیستم** تبدیل می‌کند.

---

## چرا LangChain؟

| بدون LangChain | با LangChain |
|---|---|
| کد وابسته به یک SDK | تعویض مدل با تغییر یک رشته |
| پیاده‌سازی دستی tool calling | ابزار با یک دکوراتور |
| مدیریت دستی حافظه | Checkpointer آماده |
| لاگ و دیباگ سخت | Tracing با LangSmith |
| RAG از صفر | Loader، Splitter، Retriever آماده |

---

## اکوسیستم

- **`langchain`**: Agent ها و ساختار اصلی (نسخه 1)
- **`langchain-core`**: انتزاع‌های پایه (Runnable، Message، Tool)
- **`langchain-<provider>`**: مثل `langchain-openai`، `langchain-anthropic`
- **`langchain-community`**: یکپارچه‌سازی‌های جامعه
- **`langgraph`**: اجرای stateful، گراف، حافظه، human-in-the-loop
- **`langsmith`**: مشاهده‌پذیری، ارزیابی، دیپلوی
- **`langchain-classic`**: کدهای قدیمی (chains و AgentExecutor)

---

## تغییرات مهم نسخه 1.0

- **`create_agent`** روش استاندارد ساخت Agent شد
  (جایگزین `langgraph.prebuilt.create_react_agent`)
- **Middleware** برای کنترل کامل حلقه Agent
- **Standard Content Blocks**: دسترسی یکسان به قابلیت‌های مدل‌ها
- **فضای نام ساده‌تر**: کدهای قدیمی به `langchain-classic` رفتند
- Agent ها روی **LangGraph** ساخته می‌شوند (persistence، streaming)

> اگر آموزش‌های قدیمی دیدید (`LLMChain`، `AgentExecutor`)، بدانید قدیمی هستند.

---

## نصب

```bash
python -m venv .venv
source .venv/bin/activate        # ویندوز: .venv\Scripts\activate

pip install -U langchain langgraph
pip install -U langchain-openai          # یا
pip install -U langchain-anthropic
```

```bash
export OPENAI_API_KEY="sk-..."
# یا
export ANTHROPIC_API_KEY="sk-ant-..."
```

> کلیدها را هرگز در کد یا Git ننویسید؛ از `.env` استفاده کنید.

---

## مدیریت کلیدها با .env

```bash
pip install python-dotenv
```

```python
# .env
# OPENAI_API_KEY=sk-...
# LANGSMITH_API_KEY=...

from dotenv import load_dotenv
load_dotenv()
```

- فایل `.env` را به `.gitignore` اضافه کنید
- برای production از Secret Manager استفاده کنید

---

## اولین برنامه (۳ خط)

```python
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-4o-mini")
print(model.invoke("سلام! LangChain چیست؟").content)
```

- `init_chat_model` با رشته `provider:model` مدل را می‌سازد
- تعویض ارائه‌دهنده: فقط رشته را عوض کنید
  `"anthropic:claude-sonnet-4-6"`

---

<!-- _class: part -->

# بخش ۲
## مدل‌ها و پیام‌ها

---

## Chat Model ها

```python
from langchain.chat_models import init_chat_model

model = init_chat_model(
    "anthropic:claude-sonnet-4-6",
    temperature=0.2,
    max_tokens=500,
    timeout=30,
    max_retries=2,
)
```

| پارامتر | کاربرد |
|---|---|
| `temperature` | خلاقیت (۰ = قطعی‌تر) |
| `max_tokens` | سقف طول خروجی |
| `timeout` | زمان مجاز درخواست |
| `max_retries` | تلاش مجدد خودکار |

---

## انواع پیام‌ها

```python
from langchain.messages import (
    SystemMessage, HumanMessage, AIMessage
)

messages = [
    SystemMessage("تو یک مدرس صبور پایتون هستی."),
    HumanMessage("list comprehension چیست؟"),
]
response = model.invoke(messages)
print(type(response))      # AIMessage
print(response.content)
```

- `SystemMessage`: رفتار و نقش مدل
- `HumanMessage`: ورودی کاربر
- `AIMessage`: پاسخ مدل
- `ToolMessage`: نتیجه اجرای ابزار

---

## فرمت دیکشنری

```python
messages = [
    {"role": "system", "content": "خلاصه‌نویس باش."},
    {"role": "user", "content": "این متن را خلاصه کن: ..."},
]
model.invoke(messages)
```

- معادل کلاس‌های پیام است
- برای حافظه، تاریخچه را به‌صورت لیست نگه می‌داریم

---

## متادیتای پاسخ

```python
r = model.invoke("سلام")

r.content            # متن پاسخ
r.usage_metadata     # {'input_tokens':..,'output_tokens':..}
r.response_metadata  # اطلاعات ارائه‌دهنده
r.id                 # شناسه پیام
```

> `usage_metadata` برای محاسبه هزینه و بهینه‌سازی توکن مهم است.

---

## سه روش اجرا: invoke / stream / batch

```python
# ۱) یک‌جا
model.invoke("یک شعر کوتاه بگو")

# ۲) استریم (توکن به توکن)
for chunk in model.stream("یک داستان کوتاه بگو"):
    print(chunk.text, end="", flush=True)

# ۳) چند ورودی هم‌زمان
model.batch(["سلام", "خداحافظ", "ممنون"])
```

هر سه نسخه async هم دارند: `ainvoke`، `astream`، `abatch`

---

## Async

```python
import asyncio

async def main():
    r = await model.ainvoke("سلام")
    print(r.content)

    async for chunk in model.astream("بشمار تا ۵"):
        print(chunk.text, end="")

asyncio.run(main())
```

- در سرورها (FastAPI) همیشه از نسخه async استفاده کنید

---

## Content Blocks استاندارد

```python
r = model.invoke("۲ به توان ۱۰ چند است؟")
for block in r.content_blocks:
    print(block["type"], block.get("text"))
```

- ساختار یکسان برای: متن، reasoning، tool call، تصویر، فایل
- مستقل از ارائه‌دهنده (OpenAI، Anthropic، ...)

---

## ورودی چندرسانه‌ای

```python
msg = {
    "role": "user",
    "content": [
        {"type": "text", "text": "این تصویر چیست؟"},
        {"type": "image", "url": "https://example.com/cat.jpg"},
    ],
}
model.invoke([msg])
```

- فقط مدل‌هایی که از تصویر پشتیبانی می‌کنند کار می‌کنند
- صدا، ویدیو و PDF هم در مدل‌های پشتیبان قابل ارسال است

---

<!-- _class: exercise -->

## 🧪 تمرین ۱: محیط و اولین چت‌بات

**هدف:** راه‌اندازی محیط و ساخت یک چت‌بات ترمینالی با حافظه ساده

1. محیط مجازی و نصب `langchain` و پکیج ارائه‌دهنده
2. API Key را در `.env` بگذارید
3. با `init_chat_model` یک مدل بسازید
4. حلقه‌ای بنویسید که ورودی کاربر را بگیرد و پاسخ را **استریم** کند
5. تاریخچه را در یک لیست نگه دارید تا مدل پیام‌های قبل را بداند

> **چالش:** مدل را با یک خط تغییر دهید (مثلاً OpenAI ← Anthropic) و پاسخ‌ها را مقایسه کنید.
> **چالش ۲:** در پایان هر پاسخ، تعداد توکن‌های مصرفی را چاپ کنید.

⏱ ۲۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۱

```python
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
model = init_chat_model("openai:gpt-4o-mini")

history = [{"role": "system", "content": "دستیار فارسی‌زبان مفیدی باش."}]

while True:
    q = input("شما: ")
    if q.strip() in {"exit", "quit"}:
        break
    history.append({"role": "user", "content": q})

    answer = ""
    print("ربات: ", end="")
    for chunk in model.stream(history):
        print(chunk.text, end="", flush=True)
        answer += chunk.text
    print()
    history.append({"role": "assistant", "content": answer})
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۱

**پوشش دادیم:**
- اکوسیستم LangChain و تغییرات نسخه 1.0
- نصب، مدیریت کلیدها، `init_chat_model`
- پیام‌ها، `invoke` / `stream` / `batch`، async

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** پرامپت‌ها و خروجی ساختاریافته

---

<!-- _class: part -->

# بخش ۳
## پرامپت و خروجی ساختاریافته

---

## PromptTemplate

```python
from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate.from_template(
    "یک توضیح {level} درباره {topic} بنویس."
)
text = prompt.invoke({"level": "ساده", "topic": "API"})
print(text.to_string())
```

- متغیرها با `{}` مشخص می‌شوند
- خروجی `invoke` یک `PromptValue` است

---

## ChatPromptTemplate

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "تو یک مترجم حرفه‌ای از {src} به {dst} هستی."),
    ("human", "{text}"),
])

msgs = prompt.invoke({
    "src": "انگلیسی", "dst": "فارسی",
    "text": "Good morning!"
})
model.invoke(msgs)
```

---

## MessagesPlaceholder

```python
from langchain_core.prompts import (
    ChatPromptTemplate, MessagesPlaceholder
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "دستیار مفیدی باش."),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
```

- جای مناسب برای تزریق **تاریخچه گفتگو**
- لیست پیام‌ها را مستقیم وارد پرامپت می‌کند

---

## Few-shot Prompting

```python
examples = [
    {"input": "خوشحالم", "output": "مثبت"},
    {"input": "بدترین روز بود", "output": "منفی"},
]

from langchain_core.prompts import (
    FewShotChatMessagePromptTemplate, ChatPromptTemplate
)

example_prompt = ChatPromptTemplate.from_messages(
    [("human", "{input}"), ("ai", "{output}")]
)
few_shot = FewShotChatMessagePromptTemplate(
    examples=examples, example_prompt=example_prompt
)
```

> مثال‌های خوب، ارزان‌ترین راه بهبود کیفیت هستند.

---

## اصول پرامپت‌نویسی خوب

1. **نقش** را مشخص کنید
2. **وظیفه** را دقیق و کوتاه بنویسید
3. **قالب خروجی** را تعیین کنید
4. **مثال** بدهید (few-shot)
5. **محدودیت‌ها** را صریح بگویید («اگر نمی‌دانی، بگو نمی‌دانم»)
6. پرامپت را **نسخه‌گذاری** و **تست** کنید

---

## خروجی ساختاریافته (Structured Output)

```python
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str = Field(description="نام فرد")
    age: int = Field(description="سن")
    skills: list[str]

structured = model.with_structured_output(Person)

p = structured.invoke("علی ۳۰ ساله است و پایتون و SQL بلد است.")
print(p)   # Person(name='علی', age=30, skills=[...])
```

- خروجی یک **شیء معتبرسازی‌شده** است، نه رشته
- Pydantic، TypedDict و JSON Schema پشتیبانی می‌شوند

---

## کاربردهای Structured Output

- استخراج اطلاعات از متن (NER، فاکتور، رزومه)
- طبقه‌بندی (برچسب + اطمینان)
- ساخت ورودی API ها
- تصمیم‌گیری مسیر در گراف (routing)

```python
class Route(BaseModel):
    target: Literal["billing", "tech", "sales"]
    reason: str
```

---

## Output Parser ها

```python
from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()
parser.invoke(model.invoke("سلام"))   # -> رشته
```

- `StrOutputParser`: استخراج متن
- `JsonOutputParser`: JSON آزاد
- امروز برای داده ساختاریافته ترجیح با `with_structured_output` است

---

<!-- _class: exercise -->

## 🧪 تمرین ۲: استخراج اطلاعات از رزومه

**هدف:** تبدیل متن آزاد به داده ساختاریافته

1. کلاس Pydantic بسازید: `name`، `email`، `years_experience`، `skills`، `education`
2. یک `ChatPromptTemplate` با نقش «متخصص منابع انسانی» بنویسید
3. با `with_structured_output` یک زنجیره بسازید
4. روی ۳ رزومه نمونه (فارسی و انگلیسی) اجرا کنید
5. خروجی را در یک فایل JSON ذخیره کنید

> **چالش:** فیلد `seniority` با مقادیر `Literal["junior","mid","senior"]` اضافه کنید.
> **چالش ۲:** رزومه‌ای بدهید که اطلاعاتش ناقص است؛ مدل چه می‌کند؟ چطور جلوی حدس‌زدن را بگیرید؟

⏱ ۳۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۲

```python
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

class Resume(BaseModel):
    name: str
    email: Optional[str] = Field(None, description="اگر نبود null")
    years_experience: Optional[int] = None
    skills: list[str]
    seniority: Literal["junior", "mid", "senior"]

prompt = ChatPromptTemplate.from_messages([
    ("system", "از رزومه اطلاعات را استخراج کن. "
               "هر چیزی که در متن نیست را null بگذار و حدس نزن."),
    ("human", "{text}"),
])

chain = prompt | model.with_structured_output(Resume)
result = chain.invoke({"text": resume_text})
open("out.json", "w").write(result.model_dump_json(indent=2))
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۲

**پوشش دادیم:**
- `PromptTemplate`، `ChatPromptTemplate`، few-shot
- اصول پرامپت‌نویسی
- `with_structured_output` و Pydantic

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** LCEL و Runnable ها

---

<!-- _class: part -->

# بخش ۴
## LCEL و Runnable ها

---

## Runnable چیست؟

رابط یکسان برای هر جزء قابل اجرا:

| متد | کاربرد |
|---|---|
| `invoke` | اجرای تکی |
| `batch` | اجرای دسته‌ای |
| `stream` | خروجی تدریجی |
| `ainvoke` ... | نسخه async |

مدل، پرامپت، parser، retriever و تابع‌های خودتان همه **Runnable** هستند.

---

## زنجیره با عملگر Pipe

```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | model | StrOutputParser()

chain.invoke({"src": "انگلیسی", "dst": "فارسی", "text": "Hello"})
```

```
ورودی → prompt → model → parser → خروجی
```

- **LCEL** = LangChain Expression Language
- استریم، async و batch به‌صورت خودکار

---

## RunnableLambda

```python
from langchain_core.runnables import RunnableLambda

def word_count(text: str) -> int:
    return len(text.split())

chain = (
    prompt | model | StrOutputParser()
    | RunnableLambda(word_count)
)
```

- هر تابع پایتون را وارد زنجیره کنید

---

## RunnableParallel

```python
from langchain_core.runnables import RunnableParallel

parallel = RunnableParallel(
    summary = summary_prompt | model | StrOutputParser(),
    keywords = kw_prompt | model | StrOutputParser(),
)
parallel.invoke({"text": "..."})
# {'summary': '...', 'keywords': '...'}
```

- شاخه‌ها **هم‌زمان** اجرا می‌شوند → سرعت بیشتر

---

## RunnablePassthrough

```python
from langchain_core.runnables import RunnablePassthrough

chain = {
    "context": retriever,
    "question": RunnablePassthrough(),
} | prompt | model | StrOutputParser()

chain.invoke("LangGraph چیست؟")
```

- ورودی را بدون تغییر عبور می‌دهد
- الگوی کلاسیک RAG

---

## مسیریابی (Branching)

```python
from langchain_core.runnables import RunnableBranch

branch = RunnableBranch(
    (lambda x: x["topic"] == "math", math_chain),
    (lambda x: x["topic"] == "code", code_chain),
    general_chain,       # پیش‌فرض
)
```

> برای منطق پیچیده‌تر، **LangGraph** انتخاب بهتری است.

---

## Retry و Fallback

```python
robust = chain.with_retry(stop_after_attempt=3)

fallback_chain = primary_chain.with_fallbacks([backup_chain])
```

- اگر مدل اصلی خطا داد یا rate limit شد → مدل پشتیبان
- ترکیب رایج: مدل گران → مدل ارزان‌تر

---

## Config و Callback

```python
chain.invoke(
    {"text": "..."},
    config={
        "run_name": "translate",
        "tags": ["prod", "v2"],
        "metadata": {"user_id": "u42"},
        "max_concurrency": 5,
    },
)
```

- `tags` و `metadata` در LangSmith برای فیلتر کردن مفیدند

---

## Streaming پیشرفته

```python
async for event in chain.astream_events(
    {"text": "..."}, version="v2"
):
    if event["event"] == "on_chat_model_stream":
        print(event["data"]["chunk"].text, end="")
```

- رویدادهای ریز هر مرحله (مدل، ابزار، retriever)
- مناسب UI های چت

---

## کی LCEL؟ کی Agent؟ کی LangGraph؟

| نیاز | ابزار |
|---|---|
| مسیر ثابت و خطی | LCEL |
| مدل خودش ابزار انتخاب کند | `create_agent` |
| حلقه، شاخه، حافظه، تأیید انسانی | LangGraph |

---

<!-- _class: exercise -->

## 🧪 تمرین ۳: زنجیره پردازش متن با LCEL

**هدف:** ساخت یک خط لوله موازی با Fallback

1. زنجیره‌ای بسازید که یک مقاله را بگیرد
2. **به‌صورت موازی** سه خروجی بدهد: خلاصه ۳ جمله‌ای، ۵ کلیدواژه، تحلیل احساس (مثبت/منفی/خنثی)
3. تحلیل احساس را با Structured Output بسازید
4. یک `with_fallbacks` با مدل دوم اضافه کنید
5. با `batch` روی ۵ مقاله اجرا کنید

> **چالش:** با `RunnableBranch`، اگر مقاله فنی بود خلاصه را «فنی» و اگر عمومی بود «ساده» بنویسد.
> **چالش ۲:** زمان اجرای موازی را با اجرای ترتیبی مقایسه کنید.

⏱ ۳۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۳

```python
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

def mk(instruction):
    p = ChatPromptTemplate.from_messages(
        [("system", instruction), ("human", "{text}")])
    return p | model | StrOutputParser()

pipeline = RunnableParallel(
    summary=mk("در ۳ جمله خلاصه کن."),
    keywords=mk("۵ کلیدواژه با ویرگول جدا کن."),
    sentiment=mk("فقط یکی: مثبت، منفی یا خنثی."),
)

safe = pipeline.with_fallbacks([backup_pipeline])
results = safe.batch([{"text": t} for t in articles])
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۳

**پوشش دادیم:**
- Runnable و عملگر Pipe
- `RunnableParallel`، `Passthrough`، `Branch`
- Retry، Fallback، Config، Streaming

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** RAG

---

<!-- _class: part -->

# بخش ۵
## RAG: پاسخ بر پایه داده شما

---

## RAG چیست؟

**Retrieval-Augmented Generation**

```
سؤال → جستجو در دانش → افزودن به پرامپت → پاسخ مدل
```

چرا؟
- مدل از داده خصوصی شما خبر ندارد
- اطلاعات مدل قدیمی می‌شود
- کاهش توهم (hallucination) با ارجاع به منبع

---

## خط لوله RAG

**ایندکس‌کردن (آفلاین)**
۱. Load → ۲. Split → ۳. Embed → ۴. Store

**پاسخ‌دهی (آنلاین)**
۵. Retrieve → ۶. Augment → ۷. Generate

---

## ۱) بارگذاری اسناد

```python
from langchain_community.document_loaders import (
    PyPDFLoader, WebBaseLoader, TextLoader
)

docs = PyPDFLoader("guide.pdf").load()
web = WebBaseLoader("https://example.com").load()
```

- هر سند: `Document(page_content=..., metadata={...})`
- Loader برای PDF، Word، CSV، Notion، Google Drive، SQL و ...

---

## ۲) تکه‌تکه کردن (Splitting)

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
)
chunks = splitter.split_documents(docs)
```

| پارامتر | نکته |
|---|---|
| `chunk_size` | کوچک: دقیق‌تر • بزرگ: زمینه بیشتر |
| `chunk_overlap` | جلوگیری از بریدن مفهوم وسط جمله |

---

## ۳) Embedding

```python
from langchain_openai import OpenAIEmbeddings

emb = OpenAIEmbeddings(model="text-embedding-3-small")
vec = emb.embed_query("یادگیری ماشین")
len(vec)    # بردار عددی
```

- متن → بردار؛ متن‌های هم‌معنی، بردار نزدیک دارند
- برای فارسی از مدل **چندزبانه** استفاده کنید

---

## ۴) Vector Store

```python
from langchain_core.vectorstores import InMemoryVectorStore

store = InMemoryVectorStore(emb)
store.add_documents(chunks)

hits = store.similarity_search("قیمت اشتراک چقدر است؟", k=3)
```

| محیط | گزینه‌ها |
|---|---|
| آزمایش | InMemory، Chroma، FAISS |
| Production | pgvector، Qdrant، Pinecone، Weaviate، Milvus |

---

## ۵) Retriever

```python
retriever = store.as_retriever(
    search_type="mmr",           # تنوع نتایج
    search_kwargs={"k": 4},
)
retriever.invoke("سیاست بازگشت کالا")
```

- Retriever هم یک **Runnable** است
- `mmr` از تکراری‌بودن نتایج جلوگیری می‌کند

---

## ۶ و ۷) زنجیره RAG

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "فقط با تکیه بر زمینه پاسخ بده. "
               "اگر نبود بگو «نمی‌دانم».\n\nزمینه:\n{context}"),
    ("human", "{question}"),
])

def fmt(docs): return "\n\n".join(d.page_content for d in docs)

rag = (
    {"context": retriever | fmt, "question": RunnablePassthrough()}
    | prompt | model | StrOutputParser()
)
rag.invoke("سیاست مرجوعی چیست؟")
```

---

## ارجاع به منبع (Citations)

```python
def fmt(docs):
    return "\n\n".join(
        f"[{i}] ({d.metadata.get('source')}) {d.page_content}"
        for i, d in enumerate(docs)
    )
```

- در پرامپت بخواهید با شماره منبع پاسخ دهد
- اعتماد کاربر و امکان راستی‌آزمایی

---

## RAG پیشرفته: بهبود بازیابی

- **Multi-Query**: چند بازنویسی از سؤال
- **Hybrid Search**: ترکیب BM25 (کلیدواژه) + Embedding
- **Reranking**: مرتب‌سازی مجدد با مدل Cross-Encoder
- **Parent Document**: جستجو در تکه کوچک، ارسال تکه بزرگ
- **Metadata Filtering**: فیلتر بر اساس تاریخ، بخش، زبان
- **Query Rewriting**: بازنویسی سؤال بر پایه تاریخچه

---

## Agentic RAG

به‌جای «همیشه جستجو کن»، مدل **تصمیم می‌گیرد**:

```python
from langchain.tools import tool
from langchain.agents import create_agent

@tool
def search_docs(query: str) -> str:
    """جستجو در مستندات داخلی شرکت."""
    docs = retriever.invoke(query)
    return "\n\n".join(d.page_content for d in docs)

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[search_docs],
    system_prompt="برای سؤال‌های شرکتی از search_docs استفاده کن.",
)
```

- مزیت: چند جستجو، بازنویسی سؤال، پرش از جستجوی غیرضروری

---

## خطاهای رایج RAG

| مشکل | راه‌حل |
|---|---|
| پاسخ نامربوط | بهبود chunking، reranking |
| توهم با وجود زمینه | پرامپت سخت‌گیرانه‌تر، ارجاع اجباری |
| نتایج تکراری | `mmr`، حذف تکرار |
| فارسی ضعیف | embedding چندزبانه، نرمال‌سازی متن |
| داده قدیمی | به‌روزرسانی افزایشی ایندکس |

---

## ارزیابی RAG

- **Retrieval**: آیا تکه درست پیدا شد؟ (Recall، MRR)
- **Faithfulness**: آیا پاسخ فقط از زمینه آمده؟
- **Answer relevance**: آیا به سؤال جواب داده؟

> یک **دیتاست ارزیابی** (۳۰ تا ۱۰۰ سؤال و پاسخ مرجع) بسازید و با LangSmith هر تغییر را بسنجید.

---

<!-- _class: exercise -->

## 🧪 تمرین ۴: پرسش‌وپاسخ روی اسناد (RAG)

**هدف:** ساخت یک سیستم RAG کامل روی PDF یا مستندات خودتان

1. یک یا چند PDF/فایل متنی انتخاب کنید (مثلاً قوانین شرکت یا یک کتاب)
2. بارگذاری ← تکه‌تکه‌کردن (`chunk_size=800`، `overlap=100`)
3. Embedding و ذخیره در Vector Store
4. زنجیره RAG با پرامپت «فقط از زمینه پاسخ بده»
5. در پاسخ، **نام فایل و شماره صفحه** منبع را نمایش دهید
6. ۱۰ سؤال بپرسید؛ ۳ سؤال را طوری انتخاب کنید که جوابش در سند **نیست**

> **چالش:** `chunk_size` را ۳۰۰ و ۲۰۰۰ امتحان کنید؛ کیفیت چه تغییری می‌کند؟
> **چالش ۲:** `search_type="mmr"` را مقایسه کنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۴

```python
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

docs = PyPDFLoader("handbook.pdf").load()
chunks = RecursiveCharacterTextSplitter(
    chunk_size=800, chunk_overlap=100).split_documents(docs)

store = InMemoryVectorStore(OpenAIEmbeddings(model="text-embedding-3-small"))
store.add_documents(chunks)
retriever = store.as_retriever(search_kwargs={"k": 4})

def fmt(ds):
    return "\n\n".join(
        f"[{d.metadata['source']} ص{d.metadata.get('page', '?')}]\n"
        f"{d.page_content}" for d in ds)

rag = ({"context": retriever | fmt, "question": RunnablePassthrough()}
       | prompt | model | StrOutputParser())
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۴

**پوشش دادیم:**
- خط لوله RAG: Load ← Split ← Embed ← Store ← Retrieve
- زنجیره RAG با ارجاع به منبع
- بهبود بازیابی، Agentic RAG، ارزیابی

**جلسه بعد (روز دوم):** ابزارها و Agent ها

---

<!-- _class: day -->
<!-- _paginate: false -->

# 🌙 پایان روز اول

**امروز یاد گرفتیم:** مدل‌ها ← پرامپت ← Structured Output ← LCEL ← RAG

📝 **تکلیف شب (اختیاری):** RAG خود را با ۲ تکنیک بهبود بدهید (Multi-Query یا Reranking یا فیلتر متادیتا) و نتیجه را بنویسید

---

<!-- _class: day -->
<!-- _paginate: false -->

# ☀️ شروع روز دوم

**مرور سریع روز اول** (۱۰ دقیقه)

- تفاوت `invoke` / `stream` / `batch`؟
- چرا `with_structured_output` بهتر از parse کردن متن است؟
- چرا `chunk_overlap` لازم است؟

**امروز:** Agent ها ← Middleware ← LangGraph ← Production ← پروژه نهایی

---

<!-- _class: part -->

# بخش ۶
## ابزارها و Agent ها

---

## Tool چیست؟

تابعی که مدل می‌تواند **درخواست اجرای آن را بدهد**:

```python
from langchain.tools import tool

@tool
def get_weather(city: str) -> str:
    """وضعیت آب‌وهوای یک شهر را برمی‌گرداند."""
    return f"{city}: آفتابی، ۲۵ درجه"
```

- **docstring** و **type hint** = توضیحی که مدل می‌بیند
- نام و توضیح خوب = انتخاب درست ابزار

---

## Tool Calling چگونه کار می‌کند؟

```python
model_with_tools = model.bind_tools([get_weather])
r = model_with_tools.invoke("هوای شیراز چطوره؟")

r.tool_calls
# [{'name': 'get_weather', 'args': {'city': 'شیراز'}, 'id': '...'}]
```

- مدل ابزار را **اجرا نمی‌کند**؛ فقط می‌گوید چه چیزی با چه آرگومانی
- اجرا و برگرداندن نتیجه با **شما (یا Agent)** است

---

## حلقه Agent

```
          ┌──────────────────────────┐
          ▼                          │
  پیام کاربر → مدل → ابزار لازم است؟ ─ بله → اجرای ابزار
                        │
                       خیر
                        ▼
                    پاسخ نهایی
```

۱. مدل فکر می‌کند ۲. ابزار صدا می‌زند ۳. نتیجه را می‌بیند ۴. تکرار تا پایان

---

## ساخت Agent با create_agent

```python
from langchain.agents import create_agent

agent = create_agent(
    model="anthropic:claude-sonnet-4-6",
    tools=[get_weather],
    system_prompt="دستیار فارسی‌زبان مفیدی باش.",
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "هوای شیراز چطوره؟"}]
})
print(result["messages"][-1].content)
```

---

## بررسی مراحل اجرا

```python
for step in agent.stream(
    {"messages": [{"role": "user", "content": "هوای تهران و رشت؟"}]},
    stream_mode="updates",
):
    print(step)
```

- می‌بینید مدل چه ابزاری، با چه ورودی صدا زد
- ابزارهای مستقل می‌توانند **هم‌زمان** فراخوانی شوند

---

## طراحی ابزار خوب

1. هر ابزار **یک کار** انجام دهد
2. نام فعل‌محور: `search_orders`، `create_ticket`
3. docstring دقیق: چه زمانی استفاده شود؟
4. ورودی ساده و با نوع مشخص
5. خروجی **کوتاه و مفید** (نه JSON عظیم)
6. خطا را **به‌صورت متن قابل فهم** برگردانید تا مدل اصلاح کند

---

## ابزار با Pydantic

```python
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description="عبارت جستجو")
    limit: int = Field(5, ge=1, le=20)

@tool(args_schema=SearchInput)
def search_products(query: str, limit: int = 5) -> str:
    """جستجوی محصولات فروشگاه."""
    ...
```

---

## ابزارهای آماده و MCP

- **ابزارهای یکپارچه**: جستجوی وب، SQL، ایمیل، GitHub و ...
- **MCP (Model Context Protocol)**: استاندارد اتصال ابزار از سرورهای بیرونی

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "math": {"command": "python", "args": ["math_server.py"],
             "transport": "stdio"},
})
tools = await client.get_tools()
agent = create_agent("openai:gpt-4o-mini", tools)
```

---

## خروجی ساختاریافته در Agent

```python
from pydantic import BaseModel

class Report(BaseModel):
    title: str
    summary: str
    sources: list[str]

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[search_docs],
    response_format=Report,
)
r = agent.invoke({"messages": [...]})
r["structured_response"]     # شیء Report
```

---

## Agent در برابر Workflow

| | Workflow | Agent |
|---|---|---|
| مسیر | از قبل مشخص | مدل تصمیم می‌گیرد |
| قابل پیش‌بینی | بالا | کمتر |
| انعطاف | کم | زیاد |
| هزینه/تأخیر | کمتر | بیشتر |

> **قانون طلایی:** با ساده‌ترین راه شروع کنید. فقط وقتی لازم شد Agent بسازید.

---

<!-- _class: exercise -->

## 🧪 تمرین ۵: Agent دستیار شخصی

**هدف:** ساخت Agent با چند ابزار واقعی

1. سه ابزار بنویسید: `calculator(expression)`، `get_time(timezone)`، `search_notes(query)` (جستجو در یک فایل یادداشت)
2. برای هر ابزار docstring دقیق بنویسید
3. با `create_agent` یک Agent بسازید
4. این ۴ سؤال را امتحان کنید:
   - «۱۷ ضرب در ۲۳ چند می‌شود؟»
   - «الان ساعت توکیو چند است؟»
   - «یادداشت‌هایم درباره جلسه دوشنبه چه می‌گوید؟»
   - سؤالی که **به هیچ ابزاری نیاز ندارد**
5. با `stream_mode="updates"` مراحل را ببینید

> **چالش:** ابزار `calculator` را عمداً خطا بدهید (تقسیم بر صفر). Agent چطور واکنش نشان می‌دهد؟ پیام خطا را چطور بهتر کنید؟

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۵

```python
from datetime import datetime
from zoneinfo import ZoneInfo
from langchain.tools import tool
from langchain.agents import create_agent

@tool
def calculator(expression: str) -> str:
    """یک عبارت ریاضی ساده مثل '17*23' را محاسبه می‌کند."""
    try:
        if not set(expression) <= set("0123456789+-*/(). "):
            return "خطا: فقط عدد و عملگر مجاز است."
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as e:
        return f"خطا در محاسبه: {e}"

@tool
def get_time(timezone: str) -> str:
    """ساعت فعلی یک منطقه زمانی مثل 'Asia/Tokyo' را برمی‌گرداند."""
    return datetime.now(ZoneInfo(timezone)).strftime("%H:%M")

agent = create_agent("openai:gpt-4o-mini",
                     tools=[calculator, get_time, search_notes])
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۵

**پوشش دادیم:**
- `@tool`، tool calling و حلقه Agent
- `create_agent` و خروجی ساختاریافته
- MCP، طراحی ابزار خوب، Agent در برابر Workflow

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** حافظه و Middleware

---

<!-- _class: part -->

# بخش ۷
## حافظه و Middleware

---

## دو نوع حافظه

| نوع | دامنه | ابزار |
|---|---|---|
| **کوتاه‌مدت** | یک گفتگو (thread) | Checkpointer |
| **بلندمدت** | بین گفتگوها و کاربران | Store |

---

## حافظه کوتاه‌مدت

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    checkpointer=InMemorySaver(),
)

cfg = {"configurable": {"thread_id": "user-1"}}
agent.invoke({"messages": [("user", "اسم من علی است")]}, cfg)
r = agent.invoke({"messages": [("user", "اسم من چی بود؟")]}, cfg)
```

- `thread_id` = شناسه گفتگو
- برای production: `PostgresSaver` یا `SqliteSaver`

---

## مشکل: تاریخچه بلند

- هزینه و تأخیر بالا می‌رود
- ممکن است از **پنجره زمینه** بیرون بزند
- کیفیت کاهش می‌یابد

راه‌حل‌ها:
- **Trim**: حذف پیام‌های قدیمی
- **Summarize**: خلاصه‌سازی بخش قدیمی
- **Filter**: نگه‌داشتن فقط پیام‌های مهم

---

## Middleware چیست؟

> **Middleware** نقاط توسعه حلقه Agent است؛ بدون بازنویسی Agent.

```
beforeAgent → [ beforeModel → مدل → afterModel → ابزارها ]* → afterAgent
```

کاربردها: خلاصه‌سازی، گاردریل، تأیید انسانی، انتخاب پویای ابزار و مدل، لاگ

---

## Middleware های آماده

```python
from langchain.agents.middleware import (
    SummarizationMiddleware,
    HumanInTheLoopMiddleware,
    PIIMiddleware,
)

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[read_email, send_email],
    middleware=[
        PIIMiddleware("email", strategy="redact", apply_to_input=True),
        SummarizationMiddleware(
            model="openai:gpt-4o-mini",
            trigger=("tokens", 500),
        ),
        HumanInTheLoopMiddleware(interrupt_on={"send_email": True}),
    ],
    checkpointer=InMemorySaver(),
)
```

---

## تأیید انسانی (Human-in-the-loop)

```python
from langgraph.types import Command

r = agent.invoke({"messages": [("user", "ایمیل را بفرست")]}, cfg)
# اجرا قبل از send_email متوقف می‌شود (__interrupt__)

agent.invoke(
    Command(resume={"decisions": [{"type": "approve"}]}),
    cfg,
)
```

- تصمیم‌ها: تأیید، ویرایش، رد
- **checkpointer الزامی است** (برای ذخیره حالت توقف)

---

## Middleware سفارشی

```python
from langchain.agents.middleware import AgentMiddleware

class LogMiddleware(AgentMiddleware):
    def before_model(self, state, runtime):
        print("تعداد پیام‌ها:", len(state["messages"]))
        return None

    def after_model(self, state, runtime):
        print("پاسخ مدل دریافت شد")
        return None

agent = create_agent(model, tools, middleware=[LogMiddleware()])
```

---

## Prompt و ابزار پویا

```python
from langchain.agents.middleware import dynamic_prompt, ModelRequest

@dynamic_prompt
def adaptive_prompt(request: ModelRequest) -> str:
    n = len(request.state["messages"])
    if n > 20:
        return "پاسخ‌ها را بسیار کوتاه بده."
    return "پاسخ کامل و آموزشی بده."
```

- تغییر پرامپت، مدل یا مجموعه ابزارها در **زمان اجرا**
- مثال: کاربر مبتدی ← ابزار ساده؛ کاربر حرفه‌ای ← ابزار پیشرفته

---

## حافظه بلندمدت (Store)

```python
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()
ns = ("users", "u42", "prefs")

store.put(ns, "lang", {"value": "فارسی"})
item = store.get(ns, "lang")
store.search(ns, query="زبان")
```

- ذخیره ترجیحات، واقعیت‌ها و خلاصه‌ها **بین thread ها**
- namespace = سازماندهی بر اساس کاربر/موضوع
- production: Store مبتنی بر Postgres

---

## Guardrails (گاردریل)

- **ورودی**: شناسایی prompt injection و محتوای ممنوع
- **خروجی**: حذف PII، بررسی قالب و سیاست
- **ابزار**: محدودکردن دسترسی و عملیات خطرناک
- پیاده‌سازی با middleware (`before_model` / `after_model`)

> هرگز فقط به «پرامپت سیستم» برای امنیت تکیه نکنید.

---

<!-- _class: exercise -->

## 🧪 تمرین ۶: حافظه، خلاصه‌سازی و تأیید انسانی

**هدف:** Agent قابل اعتماد با حافظه و کنترل

**بخش الف: حافظه**
1. به Agent تمرین ۵ یک `InMemorySaver` اضافه کنید
2. با دو `thread_id` متفاوت نشان دهید گفتگوها جدا هستند

**بخش ب: عملیات حساس**
3. ابزار `send_email(to, body)` بنویسید (فقط چاپ کند)
4. `HumanInTheLoopMiddleware` اضافه کنید تا قبل از ارسال متوقف شود
5. یک بار **تأیید** و یک بار **رد** کنید

> **چالش:** `SummarizationMiddleware` با آستانه کوچک اضافه کنید و گفتگوی طولانی بسازید تا خلاصه‌سازی رخ دهد.
> **چالش ۲:** یک Middleware سفارشی بنویسید که تعداد فراخوانی مدل را بشمارد.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۶ (بخش ب)

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from langchain.agents.middleware import HumanInTheLoopMiddleware

@tool
def send_email(to: str, body: str) -> str:
    """یک ایمیل ارسال می‌کند."""
    print(f"📧 به {to}: {body}")
    return "ارسال شد"

agent = create_agent(
    "openai:gpt-4o-mini", tools=[send_email],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_email": True})],
    checkpointer=InMemorySaver(),
)
cfg = {"configurable": {"thread_id": "t1"}}

agent.invoke({"messages": [("user", "به ali@x.com سلام بنویس")]}, cfg)
# متوقف شد ← حالا تصمیم بگیرید:
agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), cfg)
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۶

**پوشش دادیم:**
- حافظه کوتاه‌مدت (Checkpointer) و بلندمدت (Store)
- Middleware های آماده و سفارشی
- تأیید انسانی و Guardrails

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** LangGraph

---

<!-- _class: part -->

# بخش ۸
## LangGraph

---

## LangGraph چیست؟

**چارچوب سطح‌پایین برای Agent های stateful و طولانی‌مدت**

- حلقه و شاخه (برخلاف DAG)
- حالت (State) مشترک
- ذخیره‌سازی و ازسرگیری (persistence)
- Human-in-the-loop، streaming، time travel
- مستقل از LangChain هم قابل استفاده است

---

## مفاهیم اصلی

| مفهوم | توضیح |
|---|---|
| **State** | داده مشترک بین گره‌ها |
| **Node** | تابعی که State را می‌خواند و به‌روز می‌کند |
| **Edge** | اتصال بین گره‌ها |
| **Conditional Edge** | انتخاب مسیر بعدی بر اساس State |
| **Reducer** | قاعده ادغام مقدارهای جدید |

---

## اولین گراف

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    text: str
    result: str

def upper(state: State):
    return {"result": state["text"].upper()}

g = StateGraph(State)
g.add_node("upper", upper)
g.add_edge(START, "upper")
g.add_edge("upper", END)

graph = g.compile()
graph.invoke({"text": "hello"})   # {'text':'hello','result':'HELLO'}
```

---

## Reducer ها

```python
from typing import Annotated
from operator import add

class State(TypedDict):
    logs: Annotated[list[str], add]   # اضافه می‌شود، جایگزین نمی‌شود
    count: int                        # جایگزین می‌شود
```

- بدون reducer: مقدار جدید، مقدار قبلی را **بازنویسی** می‌کند
- `MessagesState` از قبل reducer پیام‌ها را دارد

---

## یال شرطی

```python
def route(state: State) -> str:
    return "tools" if state["messages"][-1].tool_calls else END

g.add_conditional_edges("agent", route, ["tools", END])
g.add_edge("tools", "agent")      # ساخت حلقه
```

---

## ساخت Agent دستی (ReAct)

```python
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode

llm = model.bind_tools(tools)

def agent(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"])]}

def route(state: MessagesState):
    return "tools" if state["messages"][-1].tool_calls else END

g = StateGraph(MessagesState)
g.add_node("agent", agent)
g.add_node("tools", ToolNode(tools))
g.add_edge(START, "agent")
g.add_conditional_edges("agent", route, ["tools", END])
g.add_edge("tools", "agent")
graph = g.compile()
```

> دقیقاً همان کاری که `create_agent` برایتان انجام می‌دهد.

---

## Persistence و Thread ها

```python
from langgraph.checkpoint.memory import InMemorySaver

graph = g.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "1"}}

graph.invoke({"messages": [("user", "سلام")]}, cfg)
graph.get_state(cfg)             # آخرین وضعیت
list(graph.get_state_history(cfg))   # تاریخچه چک‌پوینت‌ها
```

قابلیت‌ها: حافظه، ازسرگیری بعد از خطا، تأیید انسانی، **time travel**

---

## interrupt: توقف و ازسرگیری

```python
from langgraph.types import interrupt, Command

def approve(state):
    ok = interrupt({"question": "تأیید می‌کنی؟", "data": state["draft"]})
    return {"approved": ok}

# بعداً:
graph.invoke(Command(resume=True), cfg)
```

- اجرا همان‌جا متوقف و ذخیره می‌شود؛ می‌تواند **روزها** منتظر بماند

---

## حالت‌های Streaming

| `stream_mode` | خروجی |
|---|---|
| `values` | کل State بعد از هر گام |
| `updates` | فقط تغییرات هر گره |
| `messages` | توکن‌های مدل |
| `custom` | داده دلخواه از داخل گره |
| `debug` | جزئیات کامل |

```python
for chunk in graph.stream(inp, cfg, stream_mode="updates"):
    print(chunk)
```

---

## Command: به‌روزرسانی و مسیریابی هم‌زمان

```python
from langgraph.types import Command
from typing import Literal

def triage(state) -> Command[Literal["billing", "tech"]]:
    kind = classify(state["messages"][-1].content)
    return Command(update={"category": kind}, goto=kind)
```

- گره هم State را تغییر می‌دهد و هم مقصد بعدی را تعیین می‌کند

---

## الگوهای Workflow

- **Prompt Chaining**: خروجی هر مرحله ورودی بعدی
- **Routing**: طبقه‌بندی و ارسال به مسیر مناسب
- **Parallelization**: اجرای هم‌زمان و ادغام
- **Orchestrator-Worker**: تقسیم کار پویا به کارگرها
- **Evaluator-Optimizer**: تولید ← نقد ← بهبود (حلقه)

---

## Subgraph ها

```python
sub = StateGraph(SubState)
# ... ساخت زیرگراف ...
sub_graph = sub.compile()

parent.add_node("research", sub_graph)
```

- ماژولار کردن گراف‌های بزرگ
- هر تیم/Agent گراف خودش را دارد

---

## سیستم‌های چند-Agent

**الگوی Supervisor (Agent به‌عنوان ابزار):**

```python
@tool
def research(query: str) -> str:
    """تحقیق درباره یک موضوع."""
    r = research_agent.invoke({"messages": [("user", query)]})
    return r["messages"][-1].content

supervisor = create_agent(
    model="openai:gpt-4o",
    tools=[research, write_report],
    system_prompt="کارها را بین تخصص‌ها تقسیم کن.",
)
```

الگوهای دیگر: **Handoff** (واگذاری کنترل)، **Swarm**، **Hierarchical**

---

## چه زمانی چند-Agent؟

✅ دامنه‌های تخصصی کاملاً جدا
✅ ابزار و پرامپت خیلی زیاد برای یک Agent
✅ نیاز به اجرای موازی

⚠️ هزینه، تأخیر و پیچیدگی دیباگ بیشتر

> اول یک Agent با ابزارهای خوب؛ بعد در صورت نیاز تقسیم کنید.

---

## Time Travel

```python
history = list(graph.get_state_history(cfg))
past = history[2]                      # یک چک‌پوینت قبلی

# ازسرگیری از همان نقطه (با ویرایش State در صورت نیاز)
graph.invoke(None, past.config)
```

- بازتولید باگ، آزمایش مسیر دیگر، اصلاح تصمیم‌ها

---

## Functional API (کوتاه)

```python
from langgraph.func import entrypoint, task

@task
def fetch(url: str) -> str: ...

@entrypoint(checkpointer=InMemorySaver())
def workflow(urls: list[str]):
    futures = [fetch(u) for u in urls]
    return [f.result() for f in futures]
```

- همان قابلیت‌های persistence با سبک «کد معمولی پایتون»

---

<!-- _class: exercise -->

## 🧪 تمرین ۷: گراف «تولید ← نقد ← بهبود»

**هدف:** ساخت workflow با حلقه در LangGraph

1. State: `topic`، `draft`، `feedback`، `iterations`
2. گره `writer`: بر اساس موضوع (و بازخورد قبلی) متن می‌نویسد
3. گره `critic`: متن را نقد می‌کند و اگر خوب بود `APPROVED` می‌گوید
4. یال شرطی: اگر `APPROVED` یا `iterations >= 3` ← پایان، وگرنه برگشت به `writer`
5. با `stream_mode="updates"` اجرای حلقه را ببینید

> **چالش:** قبل از پایان، با `interrupt` از انسان تأیید نهایی بگیرید.
> **چالش ۲:** چک‌پوینت اضافه کنید و با `get_state_history` به یکی از نسخه‌های قبلی برگردید.

⏱ ۶۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۷

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class S(TypedDict):
    topic: str; draft: str; feedback: str; iterations: int

def writer(s: S):
    p = f"درباره {s['topic']} یک پاراگراف بنویس."
    if s.get("feedback"):
        p += f"\nبازخورد قبلی را اعمال کن: {s['feedback']}"
    return {"draft": model.invoke(p).content,
            "iterations": s.get("iterations", 0) + 1}

def critic(s: S):
    r = model.invoke(f"نقد کن؛ اگر عالی بود فقط APPROVED بگو:\n{s['draft']}")
    return {"feedback": r.content}

def route(s: S):
    done = "APPROVED" in s["feedback"] or s["iterations"] >= 3
    return END if done else "writer"

g = StateGraph(S)
g.add_node("writer", writer); g.add_node("critic", critic)
g.add_edge(START, "writer"); g.add_edge("writer", "critic")
g.add_conditional_edges("critic", route, ["writer", END])
graph = g.compile()
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۷

**پوشش دادیم:**
- State، Node، Edge، Reducer
- یال شرطی، حلقه، `interrupt`، `Command`
- Streaming، Subgraph، چند-Agent، Time Travel

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Production و LangSmith

---

<!-- _class: part -->

# بخش ۹
## Production و LangSmith

---

## LangSmith: مشاهده‌پذیری

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=...
export LANGSMITH_PROJECT=my-app
```

بدون تغییر کد، **همه** اجراها ثبت می‌شوند:
- ورودی/خروجی هر مرحله
- تأخیر و هزینه توکن
- خطاها و stack trace

---

## ارزیابی (Evaluation)

1. ساخت **Dataset** (ورودی + خروجی مرجع)
2. تعریف **Evaluator** (قانون‌محور یا LLM-as-judge)
3. اجرای **Experiment** و مقایسه نسخه‌ها
4. اجرای خودکار در **CI**

> بدون ارزیابی، هر تغییر پرامپت یک **قمار** است.

---

## تست Agent ها

- **Unit test**: ابزارها و توابع خالص
- **تست با مدل ساختگی** (fake model) برای منطق گراف
- **Trajectory test**: آیا ابزارهای درست به ترتیب درست صدا زده شد؟
- **Regression**: مجموعه سؤال‌های طلایی

---

## کنترل هزینه و تأخیر

- مدل کوچک برای کارهای ساده، مدل بزرگ برای دشوار
- **Prompt Caching** برای پیشوندهای ثابت
- خلاصه‌سازی و Trim تاریخچه
- کاهش تعداد/اندازه خروجی ابزارها
- اجرای موازی ابزارها
- Cache پاسخ‌ها برای سؤال‌های تکراری
- سقف تعداد گام Agent (`recursion_limit`)

---

## قابلیت اطمینان

```python
model = init_chat_model("openai:gpt-4o-mini", max_retries=3, timeout=30)

graph.invoke(inp, {"recursion_limit": 25})
```

- Retry و Fallback مدل
- Timeout روی مدل و ابزار
- Rate limiting
- Idempotency برای ابزارهایی که اثر جانبی دارند
- Checkpoint برای ازسرگیری بعد از خطا

---

## امنیت

| تهدید | مقابله |
|---|---|
| **Prompt Injection** | عدم اعتماد به متن بازیابی‌شده، تفکیک دستور/داده |
| نشت داده | PII redaction، کنترل دسترسی در retriever |
| ابزار خطرناک | حداقل دسترسی، تأیید انسانی |
| اجرای کد | Sandbox ایزوله |
| کلیدها | Secret Manager، چرخش دوره‌ای |

---

## دیپلوی

- **API**: FastAPI + استریم (SSE / WebSocket)
- **LangSmith Deployment / Agent Server**: دیپلوی گراف با persistence، صف، cron و streaming آماده
- **Docker/Kubernetes**: کنترل کامل
- Checkpointer و Store را روی **Postgres** بگذارید

```bash
pip install -U "langgraph-cli[inmem]"
langgraph dev        # اجرای محلی با Studio
```

---

## LangGraph Studio

- نمایش بصری گراف
- اجرای گام‌به‌گام و ویرایش State
- دیباگ مسیر تصمیم‌ها
- آزمایش پرامپت‌ها

---

## مهاجرت از نسخه‌های قدیمی

| قدیمی | جدید |
|---|---|
| `AgentExecutor` | `create_agent` |
| `create_react_agent` (prebuilt) | `create_agent` |
| `LLMChain` و chains کلاسیک | LCEL یا `create_agent` |
| `ConversationBufferMemory` | Checkpointer + Middleware |
| `langchain.chains.*` | `langchain-classic` |

```bash
pip install langchain-classic
```

---

## بهترین شیوه‌ها (خلاصه)

1. ساده شروع کنید: مدل → LCEL → Agent → LangGraph
2. پرامپت و ابزار را **نسخه‌گذاری و تست** کنید
3. از ابتدا **Tracing** را روشن کنید
4. ورودی/خروجی را **اعتبارسنجی** کنید
5. برای عملیات حساس **تأیید انسانی** بگذارید
6. هزینه و تأخیر را **اندازه‌گیری** کنید
7. نسخه کتابخانه‌ها را **pin** کنید

---

## پروژه‌های پیشنهادی

| سطح | پروژه |
|---|---|
| مبتدی | چت‌بات با حافظه و پرامپت سیستم |
| مبتدی | استخراج اطلاعات از رزومه (Structured Output) |
| متوسط | پرسش‌وپاسخ روی PDF های شرکت (RAG) |
| متوسط | Agent دستیار با ۳ ابزار (آب‌وهوا، جستجو، ماشین‌حساب) |
| پیشرفته | Agent پشتیبانی با تأیید انسانی و حافظه بلندمدت |
| پیشرفته | سیستم چند-Agent تحقیق و گزارش‌نویسی |

---

## منابع یادگیری

- مستندات رسمی: **docs.langchain.com**
- LangChain Academy (دوره‌های رایگان، از جمله Intro to LangGraph)
- مخازن GitHub: `langchain-ai/langchain` و `langchain-ai/langgraph`
- LangSmith: **smith.langchain.com**

> مستندات سریع تغییر می‌کنند؛ برای جزئیات API همیشه نسخه جاری مستندات را ببینید.

---

<!-- _class: exercise -->

## 🧪 تمرین ۸: Tracing و ارزیابی

**هدف:** دیدن و سنجیدن رفتار Agent

1. LangSmith را فعال کنید (`LANGSMITH_TRACING=true`)
2. Agent تمرین ۵ را اجرا کنید و trace را در داشبورد بررسی کنید
3. بررسی کنید: چند بار مدل صدا زده شد؟ هزینه توکن؟ کدام مرحله کندترین بود؟
4. یک **دیتاست ۱۰ سؤالی** بسازید (ورودی + پاسخ مورد انتظار)
5. یک evaluator ساده بنویسید (مثلاً بررسی وجود کلمه کلیدی در پاسخ)
6. پرامپت سیستم را تغییر دهید و نتیجه را مقایسه کنید

⏱ ۴۰ دقیقه

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۸

**پوشش دادیم:**
- LangSmith: Tracing و ارزیابی
- تست، هزینه، قابلیت اطمینان، امنیت
- دیپلوی و مهاجرت از نسخه‌های قدیمی

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** پروژه نهایی

---

<!-- _class: day -->

# 🏁 پروژه نهایی (Capstone)

**دستیار پشتیبانی مشتری هوشمند**

گروه‌های ۲ تا ۳ نفره • ۹۰ تا ۱۲۰ دقیقه

---

<!-- _class: exercise -->

## 🏁 صورت پروژه

سیستمی بسازید که:

1. **RAG**: به پرسش‌های متداول و مستندات محصول پاسخ دهد (با ارجاع به منبع)
2. **ابزارها**: وضعیت سفارش را بررسی کند و تیکت پشتیبانی بسازد
3. **حافظه**: گفتگو را در طول thread به یاد داشته باشد
4. **تأیید انسانی**: قبل از ایجاد تیکت یا بازپرداخت، از اپراتور تأیید بگیرد
5. **Structured Output**: دسته‌بندی درخواست (فنی/مالی/عمومی) و اولویت را برگرداند
6. **Tracing**: همه اجراها در LangSmith ثبت شوند

---

<!-- _class: exercise -->

## 🏁 معیار ارزیابی پروژه

| معیار | امتیاز |
|---|---|
| RAG درست و با منبع | ۲۰ |
| ابزارها و طراحی docstring | ۱۵ |
| حافظه و مدیریت thread | ۱۰ |
| تأیید انسانی | ۱۵ |
| Structured Output | ۱۰ |
| امنیت (PII، محدودیت ابزار) | ۱۰ |
| Tracing و دیتاست ارزیابی | ۱۰ |
| ارائه و مستندات | ۱۰ |

> **امتیاز اضافه:** معماری چند-Agent، گراف LangGraph سفارشی، یا دیپلوی با `langgraph dev`

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۹ (پایان پروژه)

- ارائه پروژه هر گروه: ۱۰ دقیقه
- بازخورد و امتیازدهی
- جمع‌بندی و گام‌های بعدی

🎓 **پایان بوت‌کمپ**

---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🎓 خلاصه

مدل ← پرامپت ← LCEL ← RAG ← Agent ← Middleware ← LangGraph ← Production

## سؤال دارید؟


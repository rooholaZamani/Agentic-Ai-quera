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
  h1 { color: #6d28d9; font-size: 1.6em; }
  h2 { color: #6d28d9; border-bottom: 3px solid #a78bfa; padding-bottom: 6px; }
  h3 { color: #5b21b6; }
  strong { color: #b45309; }
  ul, ol { padding-right: 1.2em; padding-left: 0; }
  pre, code {
    direction: ltr;
    text-align: left;
    font-family: 'Fira Code', Consolas, monospace;
  }
  pre { font-size: 0.62em; line-height: 1.45; border-radius: 10px; }
  code { background: #f5f3ff; color: #5b21b6; padding: 0 6px; border-radius: 4px; }
  pre code { background: transparent; color: inherit; padding: 0; }
  table { direction: rtl; font-size: 0.75em; margin: 0 auto; }
  th { background: #6d28d9; color: #fff; }
  blockquote { border-right: 5px solid #a78bfa; border-left: none; background: #f5f3ff; padding: 8px 18px; }
  section.lead { text-align: center; justify-content: center; background: linear-gradient(135deg,#4c1d95,#7c3aed); color: #fff; }
  section.lead h1, section.lead h2 { color: #fff; border: none; }
  section.lead strong { color: #fde68a; }
  section.part { text-align: center; justify-content: center; background: #2e1065; color: #fff; }
  section.part h1 { color: #c4b5fd; font-size: 2em; }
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
  section.small { font-size: 22px; padding: 36px 60px; }
  section.small pre { font-size: 0.55em; }
  footer { direction: ltr; }
footer: 'LangGraph Course'
---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🕸️ آموزش کامل LangGraph
## ساخت Agent و Workflow های قابل اعتماد، stateful و طولانی‌مدت

Graph API • Persistence • Human-in-the-loop • Streaming • Multi-Agent • Durable Execution

---

## مسیر این دوره

| بخش | موضوع | سطح |
|---|---|---|
| ۱ | مقدمه و اولین گراف | مبتدی |
| ۲ | Graph API: State، Node، Edge | مبتدی |
| ۳ | الگوهای Workflow و Agent | متوسط |
| ۴ | Persistence و Memory | متوسط |
| ۵ | Human-in-the-loop و Time Travel | متوسط |
| ۶ | Streaming و Subgraph | پیشرفته |
| ۷ | سیستم‌های چند-Agent | پیشرفته |
| ۸ | Durable Execution، Fault Tolerance، Functional API | پیشرفته |
| ۹ | تست، استقرار و Production | پیشرفته |

---

## برنامه بوت‌کمپ (۲ روز)

| روز اول: هسته | روز دوم: پیشرفته و Production |
|---|---|
| بخش ۱ و ۲: مقدمه، Graph API | بخش ۶: Streaming، Subgraph |
| بخش ۳: Workflow و Agent | بخش ۷: Multi-Agent |
| بخش ۴: Persistence، Memory | بخش ۸: Durable Execution، Functional API |
| بخش ۵: Human-in-the-loop | بخش ۹: تست و استقرار |
| | 🏁 پروژه نهایی (Capstone) |

🧪 بعد از هر بخش: **اسلاید تمرین** و **اسلاید راه‌حل**

---

## جدول جلسه‌ها

| جلسه | محتوا | تمرین |
|---|---|---|
| **روز اول** | | |
| ۱ | بخش ۱ و ۲: مقدمه و Graph API | تمرین ۱ |
| ۲ | بخش ۳: Workflow و Agent | تمرین ۲ |
| ۳ | بخش ۴: Persistence و Memory | تمرین ۳ |
| ۴ | بخش ۵: Human-in-the-loop و Time Travel | تمرین ۴ |
| **روز دوم** | | |
| ۵ | بخش ۶: Streaming و Subgraph | تمرین ۵ |
| ۶ | بخش ۷: Multi-Agent | تمرین ۶ |
| ۷ | بخش ۸: Durable Execution و Functional API | تمرین ۷ |
| ۸ | بخش ۹: تست و استقرار | تمرین ۸ |
| ۹ | 🏁 پروژه نهایی | Capstone |

---

## قوانین کارگاه

- هر مفهوم: **۱۰ دقیقه توضیح ← ۲۰ دقیقه تمرین**
- لپ‌تاپ آماده و API Key فعال داشته باشید
- اول خودتان تلاش کنید، بعد اسلاید راه‌حل را ببینید
- **گراف خودتان را رسم کنید** (کاغذ یا `draw_mermaid`) قبل از نوشتن کد
- کدها را **تایپ کنید**، کپی نکنید 🙂

---

## پیش‌نیازها

- پایتون پایه، `TypedDict`، توابع و `async`
- آشنایی با LangChain: مدل‌ها، پیام‌ها، ابزارها (دوره قبل)
- یک API Key برای مدل زبانی
- Python **3.11 یا بالاتر** (برای `langgraph dev`)
- (اختیاری) Docker و PostgreSQL برای بخش‌های Production

> بخش‌هایی از تمرین‌ها بدون API Key و فقط با کد خالص اجرا می‌شوند تا مفاهیم را جدا از مدل یاد بگیریم.

---

<!-- _class: part -->

# بخش ۱
## مقدمه و اولین گراف

---

## LangGraph چیست؟

**چارچوب سطح‌پایین برای ساخت Agent و Workflow های stateful، طولانی‌مدت و قابل اعتماد**

- 🔁 **حلقه و شاخه** (برخلاف DAG ساده)
- 🧠 **State** مشترک و صریح
- 💾 **Persistence**: ذخیره و ازسرگیری اجرا
- 🙋 **Human-in-the-loop**: توقف برای تأیید انسان
- 📡 **Streaming** کامل
- 🧪 **Time Travel** و دیباگ
- مستقل از LangChain هم قابل استفاده است

---

## LangGraph در برابر LangChain

| نیاز | ابزار |
|---|---|
| مسیر خطی و ساده | LCEL (`prompt \| model \| parser`) |
| Agent آماده با ابزار | `create_agent` (LangChain 1.0) |
| کنترل دقیق جریان، حلقه، شاخه، توقف انسانی | **LangGraph** |

- `create_agent` خودش **روی LangGraph ساخته شده**
- `create_react_agent` (در `langgraph.prebuilt`) **منسوخ** شده و جایش `create_agent` است

> LangGraph همان لایه‌ای است که وقتی `create_agent` کافی نیست، به آن می‌رسید.

---

## چه زمانی LangGraph؟

✅ جریان **چندمرحله‌ای** با شاخه و حلقه
✅ نیاز به **توقف و ازسرگیری** (تأیید انسانی، کارهای ساعت‌ها طول‌کشنده)
✅ **حافظه** و ادامه گفتگو
✅ کنترل دقیق **خطا، تلاش مجدد، هزینه**
✅ چند Agent با هماهنگی

❌ فقط یک فراخوانی مدل؟ ← مدل مستقیم
❌ زنجیره ساده؟ ← LCEL
❌ یک Agent استاندارد؟ ← `create_agent`

---

## تغییرات نسخه 1.0

- **نسخه پایدار** (stability-focused)؛ مفاهیم اصلی (State، Node، Edge) و مدل اجرا **بدون تغییر**
- `create_react_agent` منسوخ؛ جایگزین: **`create_agent`** از LangChain
- Persistence، Streaming و Human-in-the-loop همچنان هسته‌اند
- قابلیت‌های جدیدتر در مستندات: `error_handler`، `TimeoutPolicy`، حالت‌های `durability`، فرمت یکسان streaming (`version="v2"`)

```bash
pip install -U langgraph
```

> مثال‌های قدیمی (قبل از ۱٫۰) را با مستندات جاری تطبیق دهید.

---

## اکوسیستم

| بسته | نقش |
|---|---|
| `langgraph` | هسته: StateGraph، Functional API |
| `langgraph-checkpoint-*` | ذخیره‌سازها: Memory، SQLite، Postgres |
| `langgraph-cli` | سرور توسعه (`langgraph dev`) و ساخت |
| `langgraph-sdk` | کلاینت برای Agent Server |
| `langchain` | `create_agent`، مدل‌ها و ابزارها |
| **LangSmith** | Studio، Tracing، Deployment |

---

## نصب

```bash
python -m venv .venv && source .venv/bin/activate

pip install -U langgraph langchain langchain-openai
pip install -U "langgraph-cli[inmem]"      # برای langgraph dev
```

```bash
export OPENAI_API_KEY="sk-..."
# اختیاری برای Trace و Studio
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY="..."
```

---

## مدل ذهنی

```
          State (داده مشترک)
              │  ▲
   ┌──────────▼──┴──────────┐
   │   Node ──edge──► Node  │
   └────────────────────────┘
```

> **Node ها کار را انجام می‌دهند. Edge ها تعیین می‌کنند بعد چه شود.**

- هر Node: تابعی که **State** را می‌خواند و **به‌روزرسانی جزئی** برمی‌گرداند
- اجرا در **گام‌ها (super-step)**؛ بعد از هر گام، State ذخیره می‌شود (اگر Checkpointer باشد)
- گراف باید قبل از استفاده **`compile`** شود

---

## اولین گراف

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    text: str
    result: str

def shout(state: State):
    return {"result": state["text"].upper() + "!"}

builder = StateGraph(State)
builder.add_node("shout", shout)
builder.add_edge(START, "shout")
builder.add_edge("shout", END)

graph = builder.compile()                 # الزامی
print(graph.invoke({"text": "hello"}))
# {'text': 'hello', 'result': 'HELLO!'}
```

---

## رسم گراف

```python
print(graph.get_graph().draw_mermaid())      # متن Mermaid
# در Jupyter: graph.get_graph().draw_mermaid_png()
```

- متن Mermaid را در ابزارهایی مثل Mermaid Live Editor ببینید
- در **LangSmith Studio** هم گراف به‌صورت تعاملی نمایش داده می‌شود
- همیشه قبل از کدنویسی، گراف را **بکشید**

---

## فکر کردن به شیوه LangGraph

۱. **مراحل** فرایند را با فعل بنویسید (طبقه‌بندی، جستجو، پیش‌نویس، ...)
۲. هر مرحله را **نوع‌بندی** کنید: مدل، داده، عمل، **ورودی انسان**
۳. **State** را طراحی کنید: داده **خام**، نه متن فرمت‌شده
۴. **Node** بنویسید (هر کدام یک کار)
۵. **Edge** بکشید و شرط‌ها را تعریف کنید
۶. خطا و توقف را در نظر بگیرید

> پرامپت‌ها را داخل Node بسازید، نه در State؛ State را برای بازتولید و دیباگ تمیز نگه دارید.

---

<!-- _class: part -->

# بخش ۲
## Graph API: State، Node، Edge

---

## State Schema: سه انتخاب

| نوع | چه زمانی |
|---|---|
| **`TypedDict`** | پیش‌فرض؛ سبک و سریع |
| **`dataclass`** | وقتی **مقدار پیش‌فرض** لازم دارید |
| **Pydantic `BaseModel`** | اعتبارسنجی بازگشتی (کندتر) |

```python
from dataclasses import dataclass

@dataclass
class State:
    topic: str
    retries: int = 0
```

---

## Reducer ها

بدون Reducer: مقدار جدید، مقدار قبلی را **جایگزین** می‌کند.

```python
from operator import add
from typing import Annotated
from typing_extensions import TypedDict

class State(TypedDict):
    count: int                           # جایگزین می‌شود
    logs: Annotated[list[str], add]      # اضافه می‌شود
```

Reducer تابعی از (مقدار فعلی، به‌روزرسانی) است.
**ضروری** وقتی چند Node هم‌زمان در یک کلید می‌نویسند.

---

## پیام‌ها: add_messages و MessagesState

```python
from typing import Annotated
from typing_extensions import TypedDict
from langchain.messages import AnyMessage
from langgraph.graph.message import add_messages

class GraphState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

یا آماده و قابل توسعه:

```python
from langgraph.graph import MessagesState

class State(MessagesState):
    documents: list[str]
```

- `add_messages`: پیام جدید را اضافه می‌کند و پیام با **ID یکسان** را به‌روز می‌کند

---

## Schema ورودی و خروجی

```python
class InputState(TypedDict):
    question: str

class OutputState(TypedDict):
    answer: str

class OverallState(InputState, OutputState):
    scratch: list[str]            # داخلی

builder = StateGraph(
    OverallState,
    input_schema=InputState,
    output_schema=OutputState,
)
```

- کاربر فقط `question` می‌دهد و فقط `answer` می‌گیرد
- State داخلی می‌تواند کلیدهای بیشتری داشته باشد

---

## Node ها

```python
def simple(state: State):
    return {"count": state["count"] + 1}          # به‌روزرسانی جزئی

def with_config(state: State, config):
    thread = config["configurable"]["thread_id"]
    ...

from langgraph.runtime import Runtime
def with_runtime(state: State, runtime: Runtime[Context]):
    user = runtime.context.user_id
    ...

async def async_node(state: State) -> State: ...
```

- Node: تابع sync یا async با `state` و اختیاری `config` / `runtime`
- فقط **کلیدهایی که تغییر می‌کنند** را برگردانید
- `builder.add_node("name", fn)`؛ نام پیش‌فرض = نام تابع

---

## Edge ها

```python
from langgraph.graph import START, END

builder.add_edge(START, "a")          # ورودی
builder.add_edge("a", "b")            # ثابت
builder.add_edge("b", END)            # خروج
```

**یال شرطی:**

```python
def route(state: State) -> str:
    return "approve" if state["score"] > 0.8 else "revise"

builder.add_conditional_edges("check", route)
# یا با نگاشت صریح:
builder.add_conditional_edges("check", route,
                              {"approve": "publish", "revise": "edit"})
```

---

## یال شرطی با Literal

```python
from typing import Literal

def route(state: State) -> Literal["billing", "tech", "general"]:
    return state["category"]

builder.add_conditional_edges("classify", route)
```

- نوع بازگشتی `Literal` به **رسم گراف** هم کمک می‌کند
- مقدار بازگشتی باید **نام یک Node** (یا `END`) باشد

⚠️ برای هر Node **یک** سازوکار مسیریابی بگذارید: یال ثابت **یا** پویا، نه هر دو.

---

## اجرای موازی (Fan-out / Fan-in)

```python
builder.add_edge(START, "call_llm_1")
builder.add_edge(START, "call_llm_2")
builder.add_edge("call_llm_1", "aggregator")
builder.add_edge("call_llm_2", "aggregator")
```

```
START ─┬─► llm_1 ─┬─► aggregator
       └─► llm_2 ─┘
```

- دو شاخه در **یک گام** اجرا می‌شوند
- `aggregator` بعد از **هر دو** اجرا می‌شود
- اگر هر دو در یک کلید می‌نویسند: **Reducer** لازم است

---

## Command: به‌روزرسانی و مسیریابی هم‌زمان

```python
from typing import Literal
from langgraph.types import Command

def triage(state: State) -> Command[Literal["billing", "tech"]]:
    kind = classify(state["text"])
    return Command(
        update={"category": kind},
        goto=kind,
    )
```

- Node هم **State را تغییر می‌دهد** و هم **مقصد بعدی** را تعیین می‌کند
- دیگر `add_conditional_edges` لازم نیست
- مناسب Handoff بین Agent ها

---

## Send: شاخه‌های پویا

وقتی **تعداد شاخه‌ها** از قبل معلوم نیست:

```python
from langgraph.types import Send

def continue_to_jokes(state: OverallState):
    return [Send("generate_joke", {"subject": s})
            for s in state["subjects"]]

builder.add_conditional_edges("node_a", continue_to_jokes)
```

- هر `Send` یک اجرای Node با **State اختصاصی** است
- نتایج با **Reducer** جمع می‌شوند
- پایه الگوی Map-Reduce و Orchestrator-Worker

---

## Runtime Context

داده **ثابت در طول اجرا** (نه State): کاربر، مدل، تنظیمات

```python
from dataclasses import dataclass
from langgraph.runtime import Runtime

@dataclass
class Context:
    user_id: str
    llm_provider: str = "openai"

def node(state: State, runtime: Runtime[Context]):
    print(runtime.context.user_id)
    return {}

builder = StateGraph(State, context_schema=Context)
graph = builder.compile()
graph.invoke({"x": 1}, context={"user_id": "u42"})
```

---

## Recursion Limit

```python
graph.invoke(inputs, config={"recursion_limit": 25})
```

- سقف **گام‌ها** در یک اجرا؛ محافظ در برابر **حلقه بی‌پایان**
- رسیدن به سقف ← خطای `GraphRecursionError`
- همیشه مقدار را **صریح** تنظیم کنید و برای Agent ها سنجیده انتخاب کنید

---

## Node Caching

```python
from langgraph.cache.memory import InMemoryCache
from langgraph.types import CachePolicy

builder.add_node("expensive", expensive_fn,
                 cache_policy=CachePolicy(ttl=60))

graph = builder.compile(cache=InMemoryCache())
```

- نتیجه Node برای ورودی یکسان، تا `ttl` ثانیه **کش** می‌شود
- مناسب: جستجو، Embedding، فراخوانی‌های پرهزینه و قطعی

---

## خطاهای رایج Graph API

| خطا / مشکل | علت |
|---|---|
| `InvalidUpdateError` | دو Node هم‌زمان در یک کلید **بدون Reducer** نوشتند |
| `GraphRecursionError` | حلقه تمام نشد یا سقف کم است |
| «Node not found» | نام مقصد در یال با نام Node نمی‌خواند |
| اجرا از `END` نمی‌رسد | مسیر خروج نیست |
| کلید State حذف می‌شود | Node کل State را برنگردانده؛ فقط جزئی برگردانید |
| `compile` فراموش شد | گراف باید Compile شود |

---

<!-- _class: exercise -->

## 🧪 تمرین ۱: گراف طبقه‌بندی تیکت (بدون مدل)

**هدف:** تسلط بر State، Reducer، Node و یال شرطی

1. State با کلیدهای `text`، `category`، `reply` و `logs` (با Reducer `add`) بسازید
2. Node ها: `normalize` (حروف کوچک و trim)، `classify` (بر اساس کلیدواژه: billing/tech/general)
3. یال شرطی با `Literal` به سه Node: `billing`، `tech`، `general`
4. هر Node در `logs` اثر خود را ثبت کند
5. گراف را با `draw_mermaid()` رسم کنید
6. با ۴ ورودی (فارسی و انگلیسی، با فاصله اضافه) اجرا کنید

> **چالش:** `input_schema` و `output_schema` بگذارید تا کاربر فقط `text` بدهد و فقط `reply` بگیرد.
> **چالش ۲:** دو Node موازی (`sentiment` و `language`) اضافه کنید که قبل از `classify` اجرا شوند.

⏱ ۳۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۱

```python
from operator import add
from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    text: str
    category: str
    reply: str
    logs: Annotated[list[str], add]

def normalize(state: State):
    return {"text": state["text"].strip().lower(), "logs": ["normalize"]}

def classify(state: State):
    t = state["text"]
    if any(w in t for w in ("invoice", "refund", "فاکتور", "پرداخت")): cat = "billing"
    elif any(w in t for w in ("error", "bug", "خطا", "باگ")):          cat = "tech"
    else:                                                              cat = "general"
    return {"category": cat, "logs": [f"classify={cat}"]}

def route(state: State) -> Literal["billing", "tech", "general"]:
    return state["category"]

def make(name, reply):
    return lambda state: {"reply": reply, "logs": [name]}

b = StateGraph(State)
b.add_node("normalize", normalize); b.add_node("classify", classify)
for n, r in [("billing", "به واحد مالی ارجاع شد"), ("tech", "به پشتیبانی فنی ارجاع شد"),
             ("general", "پیام شما ثبت شد")]:
    b.add_node(n, make(n, r)); b.add_edge(n, END)
b.add_edge(START, "normalize"); b.add_edge("normalize", "classify")
b.add_conditional_edges("classify", route)
graph = b.compile()

print(graph.get_graph().draw_mermaid())
print(graph.invoke({"text": "  خطا در ورود!  "}))
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۱

**پوشش دادیم:**
- LangGraph چیست و چه زمانی لازم است
- مدل ذهنی: State، Node، Edge، `compile`
- Reducer، MessagesState، Schema ورودی/خروجی
- یال شرطی، `Command`، `Send`، Runtime Context

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** الگوهای Workflow و Agent

---

<!-- _class: part -->

# بخش ۳
## الگوهای Workflow و Agent

---

## Workflow در برابر Agent

| | Workflow | Agent |
|---|---|---|
| مسیر | از قبل در کد تعیین‌شده | مدل در زمان اجرا تصمیم می‌گیرد |
| قابل پیش‌بینی | بالا | کمتر |
| هزینه/تأخیر | کمتر | بیشتر |
| مناسب | فرایند مشخص | مسئله باز |

> **قانون:** ساده‌ترین الگو که کار را حل کند.

---

## الگوی ۱: Prompt Chaining

خروجی هر مرحله، ورودی بعدی؛ یک **دروازه (Gate)** تصمیم می‌گیرد.

```python
def check_punchline(state: State):
    if "?" in state["joke"] or "!" in state["joke"]:
        return "Pass"
    return "Fail"

builder.add_conditional_edges(
    "generate_joke", check_punchline,
    {"Fail": "improve_joke", "Pass": END},
)
builder.add_edge("improve_joke", "polish_joke")
```

مناسب: ترجمه ← بازبینی ← قالب‌بندی، تولید ← اعتبارسنجی ← اصلاح

---

## الگوی ۲: Parallelization

```python
builder.add_edge(START, "call_llm_1")
builder.add_edge(START, "call_llm_2")
builder.add_edge("call_llm_1", "aggregator")
builder.add_edge("call_llm_2", "aggregator")
```

- چند کار **مستقل** هم‌زمان؛ بعد ادغام
- مثال: خلاصه + کلیدواژه + احساس، یا چند نگاه به یک سند
- افزایش سرعت یا **رأی‌گیری** برای اطمینان
- کلیدهای مشترک ← **Reducer**

---

## الگوی ۳: Routing

```python
from typing import Literal
from pydantic import BaseModel, Field

class Route(BaseModel):
    step: Literal["poem", "story", "joke"] = Field(
        description="مرحله بعدی")

router = llm.with_structured_output(Route)

def route_decision(state: State):
    return router.invoke(state["input"]).step      # نام Node بعدی

builder.add_conditional_edges("router", route_decision,
    {"poem": "poem_node", "story": "story_node", "joke": "joke_node"})
```

- مدل با **Structured Output** مسیر را انتخاب می‌کند؛ مقصدها **ثابت** و محدودند

---

## الگوی ۴: Orchestrator-Worker

```python
import operator
from typing import Annotated
from langgraph.types import Send

class State(TypedDict):
    topic: str
    sections: list[str]
    completed: Annotated[list[str], operator.add]
    report: str

def orchestrator(state):        # برنامه‌ریز: بخش‌ها را تعیین می‌کند
    plan = planner.invoke(state["topic"])
    return {"sections": plan.sections}

def assign_workers(state):      # یک Worker برای هر بخش
    return [Send("worker", {"section": s}) for s in state["sections"]]

def worker(state):
    return {"completed": [write(state["section"])]}

builder.add_conditional_edges("orchestrator", assign_workers, ["worker"])
builder.add_edge("worker", "synthesizer")
```

---

## الگوی ۵: Evaluator-Optimizer

```
 Generator ──► Evaluator ──► پذیرفته؟ ──► END
     ▲                           │ نه
     └──────── بازخورد ◄─────────┘
```

```python
builder.add_conditional_edges(
    "evaluator", route_joke,
    {"Accepted": END, "Rejected + Feedback": "generator"},
)
```

- مدل اول تولید می‌کند، مدل دوم **نقد** می‌کند، حلقه تا رضایت
- حتماً **سقف تکرار** بگذارید (شمارنده در State یا `recursion_limit`)

---

## الگوی ۶: Agent (حلقه ابزار)

```
START ─► llm_call ─► ابزار لازم است؟ ─ بله ─► tool_node ─┐
              ▲                         │                 │
              │                        خیر                │
              │                         ▼                 │
              └────────────────────── END ◄───────────────┘ (نتیجه به llm_call)
```

۱. مدل فکر می‌کند ← ۲. ابزار صدا می‌زند ← ۳. نتیجه را می‌بیند ← ۴. تکرار تا پایان

---

## ساخت Agent دستی (۱): مدل و ابزار

```python
from langchain.chat_models import init_chat_model
from langchain.tools import tool

@tool
def multiply(a: int, b: int) -> int:
    """دو عدد را ضرب می‌کند."""
    return a * b

@tool
def add(a: int, b: int) -> int:
    """دو عدد را جمع می‌کند."""
    return a + b

tools = [multiply, add]
tools_by_name = {t.name: t for t in tools}
llm = init_chat_model("openai:gpt-4o-mini").bind_tools(tools)
```

---

<!-- _class: small -->

## ساخت Agent دستی (۲): Node ها و یال‌ها

```python
from typing import Literal
from langchain_core.messages import SystemMessage, ToolMessage
from langgraph.graph import StateGraph, MessagesState, START, END

def llm_call(state: MessagesState):
    msgs = [SystemMessage("با ابزارها محاسبه کن.")] + state["messages"]
    return {"messages": [llm.invoke(msgs)]}

def tool_node(state: MessagesState):
    out = []
    for call in state["messages"][-1].tool_calls:
        result = tools_by_name[call["name"]].invoke(call["args"])
        out.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
    return {"messages": out}

def should_continue(state: MessagesState) -> Literal["tool_node", END]:
    return "tool_node" if state["messages"][-1].tool_calls else END

b = StateGraph(MessagesState)
b.add_node("llm_call", llm_call); b.add_node("tool_node", tool_node)
b.add_edge(START, "llm_call")
b.add_conditional_edges("llm_call", should_continue, ["tool_node", END])
b.add_edge("tool_node", "llm_call")
agent = b.compile()
```

---

## Agent دستی یا create_agent؟

| | `create_agent` | گراف دستی |
|---|---|---|
| سرعت شروع | بسیار سریع | کندتر |
| سفارشی‌سازی | **Middleware** | کنترل کامل |
| مناسب | اغلب Agent ها | منطق خاص، چند فاز، HITL پیچیده |

```python
from langchain.agents import create_agent
agent = create_agent(model="openai:gpt-4o-mini", tools=tools)
```

> `create_agent` هم روی LangGraph است؛ Checkpointer، Streaming و `interrupt` را به ارث می‌برد.

---

## کدام الگو؟

| وضعیت | الگو |
|---|---|
| مراحل خطی با کنترل کیفیت | Chaining |
| کارهای مستقل | Parallelization |
| ورودی‌های متنوع با مسیرهای مجزا | Routing |
| تعداد زیرکار نامعلوم | Orchestrator-Worker |
| کیفیت قابل ارزیابی و بهبود | Evaluator-Optimizer |
| مسئله باز، ابزار متعدد | Agent |

---

<!-- _class: exercise -->

## 🧪 تمرین ۲: Agent دستی با ابزار و محافظ

**هدف:** ساخت حلقه Agent از صفر و کنترل آن

1. دو ابزار بنویسید: `add` و `multiply` (با docstring دقیق)
2. Agent را با `StateGraph(MessagesState)`، `llm_call`، `tool_node` و یال شرطی بسازید
3. سؤال «`(۱۷ ضرب در ۲۳) به‌علاوه ۱۰۰` چند می‌شود؟» را بپرسید و پیام‌ها را چاپ کنید
4. `recursion_limit=4` بگذارید و ببینید چه می‌شود (`GraphRecursionError`)
5. خطا را بگیرید و پیام مناسب نمایش دهید

> **چالش:** یک Node `guard` اضافه کنید که اگر مدل بیش از ۳ بار ابزار صدا زد، به جواب «نیاز به تأیید» برود.
> **چالش ۲:** الگوی Orchestrator-Worker را با `Send` برای «نوشتن ۳ بند درباره یک موضوع» پیاده کنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۲

```python
from langgraph.errors import GraphRecursionError

# (تعریف ابزارها، llm_call، tool_node، should_continue و گراف مطابق اسلایدهای قبل)
agent = b.compile()

question = {"messages": [("user", "(17 ضرب در 23) به‌علاوه 100 چند می‌شود؟")]}

result = agent.invoke(question, config={"recursion_limit": 25})
for m in result["messages"]:
    m.pretty_print()                       # دنباله کامل: Human, AI(tool_calls), Tool, ...

try:
    agent.invoke(question, config={"recursion_limit": 4})
except GraphRecursionError:
    print("⚠️ Agent از سقف گام‌ها گذشت؛ سؤال را ساده‌تر کنید.")
```

**انتظار:** پیام‌ها شامل دو فراخوانی ابزار (ضرب، سپس جمع) و پاسخ نهایی ۴۹۱ است؛ با `recursion_limit` کوچک، `GraphRecursionError` رخ می‌دهد.

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۲

**پوشش دادیم:**
- Workflow در برابر Agent
- پنج الگوی Workflow: Chaining، Parallel، Routing، Orchestrator-Worker، Evaluator-Optimizer
- ساخت حلقه Agent دستی با ابزار
- `create_agent` در برابر گراف دستی

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** Persistence و Memory

---

<!-- _class: part -->

# بخش ۴
## Persistence و Memory

---

## دو لایه حافظه

| نوع | دامنه | ابزار |
|---|---|---|
| **کوتاه‌مدت** | یک Thread (یک گفتگو) | **Checkpointer** |
| **بلندمدت** | بین Thread ها و کاربران | **Store** |

```python
graph = builder.compile(checkpointer=checkpointer, store=store)
```

> بیشتر اپلیکیشن‌ها هر دو را با هم دارند.

---

## Checkpointer، Thread و Checkpoint

- **Checkpoint**: عکسی از State بعد از هر گام
- **Thread**: دنباله‌ای از Checkpoint ها با یک شناسه (مثلاً یک گفتگو)
- با Checkpointer می‌توانید: ادامه گفتگو، توقف و ازسرگیری، **Time Travel**، تحمل خطا

```python
from langgraph.checkpoint.memory import InMemorySaver

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "user-1"}}

graph.invoke({"messages": [("user", "اسم من علی است")]}, config)
r = graph.invoke({"messages": [("user", "اسم من چی بود؟")]}, config)
```

---

## مشاهده State

```python
config = {"configurable": {"thread_id": "user-1"}}

snapshot = graph.get_state(config)          # آخرین Checkpoint
snapshot.values        # State فعلی
snapshot.next          # Node های بعدی (خالی = تمام شده)
snapshot.config        # شامل checkpoint_id
snapshot.metadata

history = list(graph.get_state_history(config))   # از جدید به قدیم
```

- `get_state` با `checkpoint_id` هم Checkpoint مشخصی را برمی‌گرداند

---

## ذخیره‌سازهای Production

| Checkpointer | کاربرد |
|---|---|
| `InMemorySaver` / `MemorySaver` | آزمایش (با ری‌استارت **از بین می‌رود**) |
| `SqliteSaver` | توسعه محلی |
| `PostgresSaver` / `AsyncPostgresSaver` | **Production** |

```python
from langgraph.checkpoint.postgres import PostgresSaver

with PostgresSaver.from_conn_string("postgresql://user:pw@host/db") as cp:
    cp.setup()                      # یک‌بار: ساخت جدول‌ها
    graph = builder.compile(checkpointer=cp)
```

- `thread_id` برای Postgres باید **کمتر از ۲۵۵ کاراکتر** باشد
- با **Agent Server** (LangSmith) نیازی به راه‌اندازی دستی نیست

---

## امنیت و نگهداری Checkpoint ها

- Checkpoint ها شامل **کل State** (پیام‌ها، داده کاربر) هستند
- **رمزنگاری** با `EncryptedSerializer` (کلید از `LANGGRAPH_AES_KEY`)

```python
from langgraph.checkpoint.serde.encrypted import EncryptedSerializer
serde = EncryptedSerializer.from_pycryptodome_aes()   # کلید از env
```

- در گفتگوهای بلند، Checkpoint ها **انباشته** می‌شوند ← سیاست **پاک‌سازی** (مثلاً حذف قدیمی‌تر از N روز)
- فهرست همه Thread ها: `checkpointer.list(None)`

---

## مدیریت تاریخچه بلند

مشکل: هزینه، تأخیر و پر شدن پنجره زمینه

```python
from langchain_core.messages import RemoveMessage

def trim_history(state: MessagesState):
    old = state["messages"][:-6]                   # فقط ۶ پیام آخر بماند
    return {"messages": [RemoveMessage(id=m.id) for m in old]}
```

- `RemoveMessage` با `add_messages` پیام را **حذف** می‌کند
- راه‌های دیگر: **خلاصه‌سازی** پیام‌های قدیمی، فیلتر
- در `create_agent`: `SummarizationMiddleware`

---

## Store: حافظه بلندمدت

```python
from langgraph.store.memory import InMemoryStore
import uuid

store = InMemoryStore()
namespace = ("user-42", "memories")           # چندتایی: سازماندهی

store.put(namespace, str(uuid.uuid4()), {"food_preference": "پیتزا"})
items = store.search(namespace)               # همه موارد
```

- ذخیره **بین Thread ها** (برخلاف Checkpointer)
- **Namespace**: مثل پوشه؛ بر اساس کاربر/سازمان/موضوع
- Production: Store مبتنی بر **Postgres**

---

## جستجوی معنایی در Store

```python
from langchain.embeddings import init_embeddings

store = InMemoryStore(
    index={
        "embed": init_embeddings("openai:text-embedding-3-small"),
        "dims": 1536,
        "fields": ["food_preference", "$"],
    }
)

hits = store.search(
    ("user-42", "memories"),
    query="کاربر چه غذایی دوست دارد؟",
    limit=3,
)
```

- بازیابی **براساس معنا**، نه نام کلید

---

## Store داخل Node

```python
from langgraph.runtime import Runtime

def chat(state: MessagesState, runtime: Runtime[Context]):
    ns = (runtime.context.user_id, "memories")
    memories = runtime.store.search(ns)
    ...
    runtime.store.put(ns, str(uuid.uuid4()), {"fact": "..."})
    return {...}

graph = builder.compile(checkpointer=cp, store=store)
graph.invoke(inputs, config, context={"user_id": "u42"})
```

- در Node ها: `runtime.store` (sync: `put/search/get`؛ async: `aput/asearch/aget`)

---

## چه چیزی را حافظه کنیم؟

| نوع | مثال | کجا |
|---|---|---|
| **معنایی (Semantic)** | ترجیحات و واقعیت‌های کاربر | Store |
| **رویدادی (Episodic)** | نمونه‌های موفق قبلی | Store |
| **رویه‌ای (Procedural)** | دستورالعمل‌های بهبودیافته | Store |
| **گفتگو** | پیام‌های همین جلسه | Checkpointer |

> فقط **آنچه ارزش دارد** را ذخیره کنید و به کاربر امکان **حذف** بدهید (حریم خصوصی).

---

<!-- _class: exercise -->

## 🧪 تمرین ۳: چت‌بات با حافظه کوتاه‌مدت و بلندمدت

**هدف:** تفاوت Checkpointer و Store را در عمل ببینید

1. گراف چت ساده با `MessagesState` و یک مدل بسازید
2. با `InMemorySaver` و دو `thread_id` نشان دهید گفتگوها **جدا** هستند
3. `InMemoryStore` اضافه کنید: اگر پیام با «به خاطر بسپار:» شروع شد، حقیقت را در Store ذخیره کند
4. در Node، حقیقت‌های کاربر را بخواند و در System Message بگذارد
5. در **Thread جدید**، بپرسید «برای شام چه پیشنهاد می‌دهی؟» و ببینید حافظه کار می‌کند
6. `get_state_history` را چاپ و تعداد Checkpoint ها را بررسی کنید

> **چالش:** `trim_history` با `RemoveMessage` بنویسید تا فقط ۶ پیام آخر نگه داشته شود.
> **چالش ۲:** `SqliteSaver` را جایگزین کنید و پس از ری‌استارت اسکریپت ادامه گفتگو را بسنجید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۳

```python
import uuid
from dataclasses import dataclass
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.runtime import Runtime
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

@dataclass
class Context:
    user_id: str

llm = init_chat_model("openai:gpt-4o-mini")

def chat(state: MessagesState, runtime: Runtime[Context]):
    ns = (runtime.context.user_id, "memories")
    facts = "\n".join(m.value["fact"] for m in runtime.store.search(ns))
    last = state["messages"][-1].content
    if last.startswith("به خاطر بسپار:"):
        runtime.store.put(ns, str(uuid.uuid4()), {"fact": last.split(":", 1)[1].strip()})
    reply = llm.invoke([SystemMessage(f"آنچه درباره کاربر می‌دانی:\n{facts}")] + state["messages"])
    return {"messages": [reply]}

b = StateGraph(MessagesState, context_schema=Context)
b.add_node("chat", chat); b.add_edge(START, "chat"); b.add_edge("chat", END)
graph = b.compile(checkpointer=InMemorySaver(), store=InMemoryStore())

ctx = {"user_id": "u1"}
graph.invoke({"messages": [("user", "به خاطر بسپار: من گیاه‌خوارم")]},
             {"configurable": {"thread_id": "t1"}}, context=ctx)
r = graph.invoke({"messages": [("user", "برای شام چه پیشنهاد می‌دهی؟")]},
                 {"configurable": {"thread_id": "t2"}}, context=ctx)   # Thread جدید
print(r["messages"][-1].content)
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۳

**پوشش دادیم:**
- Checkpointer، Thread، Checkpoint
- `get_state` و `get_state_history`
- Postgres، رمزنگاری و پاک‌سازی
- Store، Namespace، جستجوی معنایی
- مدیریت تاریخچه بلند

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** Human-in-the-loop و Time Travel

---

<!-- _class: part -->

# بخش ۵
## Human-in-the-loop و Time Travel

---

## چرا انسان در حلقه؟

- عملیات **برگشت‌ناپذیر**: پرداخت، حذف، ارسال ایمیل
- **ویرایش** پیش‌نویس قبل از انتشار
- **تأیید** در تصمیم‌های پرریسک
- جمع‌آوری **اطلاعات ناقص** از کاربر وسط اجرا

> `interrupt()` اجرا را متوقف و **State را ذخیره** می‌کند؛ می‌تواند **دقایق یا روزها** منتظر بماند.

---

## نیازمندی‌های interrupt

۱. **Checkpointer** (برای ذخیره حالت توقف)
۲. **`thread_id`** در config
۳. مقدار **قابل سریال‌سازی** (JSON)

```python
from langgraph.types import interrupt

def approval_node(state: State):
    approved = interrupt("این عملیات را تأیید می‌کنید؟")
    return {"approved": approved}
```

مقدار `interrupt(...)` به **فراخواننده** نمایش داده می‌شود، و مقدار ازسرگیری به‌عنوان **خروجی** `interrupt()` برمی‌گردد.

---

## ازسرگیری با Command(resume=...)

```python
from langgraph.types import Command

config = {"configurable": {"thread_id": "thread-1"}}

result = graph.invoke({"input": "data"}, config)
print(result["__interrupt__"])             # اطلاعات توقف

# بعداً، با همان thread_id
final = graph.invoke(Command(resume=True), config)
```

- `invoke` در حالت پیش‌فرض: توقف در `result["__interrupt__"]` می‌آید
- برای ازسرگیری **فقط** `Command(resume=...)` بدهید (نه `Command(update=...)`)

---

## الگوی تأیید/رد

```python
from typing import Literal
from langgraph.types import interrupt, Command

def approval(state: State) -> Command[Literal["proceed", "cancel"]]:
    ok = interrupt({
        "question": "ادامه دهیم؟",
        "details": state["action_details"],
    })
    return Command(goto="proceed" if ok else "cancel")
```

```
 request ─► approval ─┬─ تأیید ─► proceed
                      └─ رد ────► cancel
```

ازسرگیری: `Command(resume=True)` یا `Command(resume=False)`

---

## الگوی ویرایش State

```python
def review_draft(state: State):
    edited = interrupt({
        "instruction": "پیش‌نویس را بازبینی و در صورت نیاز ویرایش کنید",
        "draft": state["draft"],
    })
    return {"draft": edited}                  # متن ویرایش‌شده انسان

# ازسرگیری
graph.invoke(Command(resume="متن اصلاح‌شده توسط ویراستار"), config)
```

- انسان می‌تواند **تأیید، رد یا ویرایش** کند
- هر مقدار JSON می‌تواند ازسرگیری شود: بله/خیر، متن، دیکشنری

---

## چند interrupt هم‌زمان

وقتی چند شاخه موازی هر کدام `interrupt` می‌زنند:

```python
result = graph.invoke(inputs, config)
pending = result["__interrupt__"]            # فهرست Interrupt ها

resume_map = {i.id: f"پاسخ به: {i.value}" for i in pending}
graph.invoke(Command(resume=resume_map), config)
```

- هر Interrupt شناسه `id` دارد؛ **نگاشت id ← پاسخ** بدهید

---

## قوانین مهم interrupt

۱. **`try/except` کلی دور `interrupt()` نگذارید**؛ توقف با Exception کار می‌کند و ممکن است قورت داده شود
۲. **Node از ابتدا دوباره اجرا می‌شود**؛ کد قبل از `interrupt` دوباره اجرا می‌شود
۳. ترتیب فراخوانی `interrupt` ها **ثابت** باشد (تطبیق بر اساس اندیس)
۴. مقدار **ساده و قابل سریال‌سازی**، نه تابع یا شیء کلاس
۵. اثر جانبی قبل از `interrupt` باید **idempotent** باشد یا **بعد** از آن بیاید
۶. اعتبارسنجی با **یال شرطی**، نه `while True` دور `interrupt`

---

## ❌ و ✅ نمونه

```python
# ❌ اثر جانبی قبل از interrupt: در ازسرگیری دوباره اجرا می‌شود
def bad(state):
    send_email(state["draft"])                     # ممکن است ۲ بار ارسال شود!
    ok = interrupt("تأیید؟")
    ...

# ✅ تأیید اول، اثر جانبی بعد
def ask(state):
    return {"ok": interrupt("تأیید؟")}

def act(state):
    if state["ok"]:
        send_email(state["draft"])
    return {}
```

---

## اعتبارسنجی ورودی انسان

```python
def get_age_node(state: FormState):
    question = state.get("pending_question") or "سن شما چند است؟"
    answer = interrupt(question)
    if isinstance(answer, int) and answer > 0:
        return {"age": answer, "pending_question": None}
    return {"pending_question": f"«{answer}» سن معتبر نیست."}

builder.add_conditional_edges("collect_age", route)  # اگر pending بود ← دوباره همین Node
```

- هر اجرا **یک** `interrupt`؛ حلقه را با یال شرطی بسازید

---

## HITL با ابزار و create_agent

```python
from langchain.agents.middleware import HumanInTheLoopMiddleware

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[send_email],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_email": True})],
    checkpointer=InMemorySaver(),
)
```

- در Agent آماده: Middleware همین کار را برای ابزارهای حساس انجام می‌دهد
- در گراف دستی: `interrupt()` داخل Node یا خود ابزار

---

## Static Breakpoint (دیباگ)

```python
graph = builder.compile(
    interrupt_before=["node_a"],
    interrupt_after=["node_b"],
    checkpointer=checkpointer,
)

graph.invoke(inputs, config)       # تا اولین breakpoint
graph.invoke(None, config)         # ادامه تا بعدی
```

- مناسب **دیباگ** (و Studio)
- برای HITL واقعی **`interrupt()`** را ترجیح دهید، نه Breakpoint ایستا

---

## Time Travel: دیدن تاریخچه

```python
history = list(graph.get_state_history(config))     # جدید ← قدیم
for s in history:
    print(s.next, s.config["configurable"]["checkpoint_id"])

# انتخاب Checkpoint قبل از یک Node
before_joke = next(s for s in history if s.next == ("write_joke",))
```

- هر Checkpoint مشخص می‌کند **Node بعدی** (`next`) چیست

---

## Time Travel: Replay و Fork

```python
# ۱) Replay: ازسرگیری از همان نقطه
replay = graph.invoke(None, before_joke.config)

# ۲) Fork: تغییر State و ادامه روی شاخه جدید
fork_config = graph.update_state(
    before_joke.config,
    values={"topic": "مرغ‌ها"},
    as_node="generate_topic",          # اختیاری
)
fork = graph.invoke(None, fork_config)
```

⚠️ نکات:
- **Node های قبل** از Checkpoint دوباره اجرا **نمی‌شوند**؛ Node های **بعد** (فراخوانی مدل/API) **دوباره** اجرا می‌شوند
- `update_state` Thread را **برنمی‌گرداند**؛ **شاخه جدید** می‌سازد و تاریخچه اصلی می‌ماند

---

## کاربردهای Time Travel

- **بازتولید باگ** Agent از نقطه دقیق خطا
- آزمایش «اگر مدل چیز دیگری می‌گفت؟»
- اصلاح تصمیم غلط و ادامه
- بازبینی مسیر برای **ممیزی** (Audit)

> ترکیب با LangSmith Studio، دیباگ را بسیار ساده می‌کند.

---

<!-- _class: exercise small -->

## 🧪 تمرین ۴: تأیید بازپرداخت و سفر در زمان

**هدف:** HITL کامل با Rollback و Fork

1. State: `amount` و `status`
2. Node `approval` با `interrupt` که مبلغ را به انسان نشان دهد و با `Command(goto=...)` به `execute` یا `cancel` برود
3. اجرا ← بررسی `result["__interrupt__"]` ← ازسرگیری با `True`
4. **Thread دوم:** این بار با `False` رد کنید و `status` را ببینید
5. با `get_state_history` Checkpoint قبل از `approval` را پیدا کنید
6. با `update_state` مبلغ را به ۱۰۰ تغییر داده و Fork را اجرا کنید (دوباره به تأیید می‌رسد)

> **چالش:** اگر مبلغ بالای ۱۰۰۰ بود تأیید لازم باشد، وگرنه خودکار انجام شود.
> **چالش ۲:** الگوی «ویرایش» بسازید: انسان متن پیام مشتری را اصلاح کند.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۴

```python
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    amount: int
    status: str

def approval(state: State) -> Command[Literal["execute", "cancel"]]:
    ok = interrupt({"question": f"بازپرداخت {state['amount']} تومان تأیید شود؟"})
    return Command(goto="execute" if ok else "cancel")

b = StateGraph(State)
b.add_node("approval", approval)
b.add_node("execute", lambda s: {"status": "paid"})
b.add_node("cancel", lambda s: {"status": "rejected"})
b.add_edge(START, "approval"); b.add_edge("execute", END); b.add_edge("cancel", END)
graph = b.compile(checkpointer=InMemorySaver())

cfg = {"configurable": {"thread_id": "refund-1"}}
print(graph.invoke({"amount": 500}, cfg)["__interrupt__"])
print(graph.invoke(Command(resume=True), cfg))          # status: paid

# Fork: برگشت به قبل از approval با مبلغ جدید
history = list(graph.get_state_history(cfg))
before = next(s for s in history if s.next == ("approval",))
fork_cfg = graph.update_state(before.config, {"amount": 100})
print(graph.invoke(None, fork_cfg)["__interrupt__"])    # دوباره منتظر تأیید
print(graph.invoke(Command(resume=False), fork_cfg))    # status: rejected
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۴

**پوشش دادیم:**
- `interrupt()` و `Command(resume=...)`
- الگوهای تأیید/رد، ویرایش، اعتبارسنجی
- قوانین مهم و اشتباهات رایج
- Breakpoint ایستا
- Time Travel: Replay و Fork

**جلسه بعد (روز دوم):** Streaming و Subgraph

---

<!-- _class: day -->
<!-- _paginate: false -->

# 🌙 پایان روز اول

**امروز یاد گرفتیم:** Graph API ← Workflow و Agent ← Persistence ← Human-in-the-loop

📝 **تکلیف شب (اختیاری):** یک فرایند کاری واقعی خودتان (مثلاً تأیید هزینه یا بررسی قرارداد) را به‌صورت گراف روی کاغذ بکشید: Node ها، State و نقاط توقف انسانی

---

<!-- _class: day -->
<!-- _paginate: false -->

# ☀️ شروع روز دوم

**مرور سریع روز اول** (۱۰ دقیقه)

- چرا Reducer لازم است؟
- تفاوت Checkpointer و Store؟
- چرا کد قبل از `interrupt` دوباره اجرا می‌شود؟
- Replay و Fork چه فرقی دارند؟

**امروز:** Streaming ← Multi-Agent ← Durable Execution ← تست و استقرار ← پروژه نهایی

---

<!-- _class: part -->

# بخش ۶
## Streaming و Subgraph

---

## چرا Streaming؟

- تجربه کاربری: **توکن‌به‌توکن** به‌جای انتظار طولانی
- نمایش **پیشرفت** مراحل (در حال جستجو ... در حال نوشتن ...)
- مشاهده **ابزارها** و تصمیم‌های Agent
- رویدادهای **سفارشی** (درصد پیشرفت)

```python
for chunk in graph.stream(inputs, stream_mode="updates"):
    print(chunk)
```

---

## حالت‌های Streaming

| `stream_mode` | خروجی |
|---|---|
| `values` | **کل State** بعد از هر گام |
| `updates` | **تغییرات** هر Node |
| `messages` | **توکن‌های** مدل (به‌همراه metadata) |
| `custom` | داده دلخواه از داخل Node |
| `checkpoints` | رویدادهای Checkpoint (نیاز به Checkpointer) |
| `tasks` | شروع و پایان Task ها (نیاز به Checkpointer) |
| `debug` | ترکیب `checkpoints` و `tasks` با جزئیات |

---

## values و updates

```python
# کل State بعد از هر گام
for state in graph.stream({"topic": "بستنی"}, stream_mode="values"):
    print(state)

# فقط تغییر هر Node: {"node_name": {...}}
for chunk in graph.stream({"topic": "بستنی"}, stream_mode="updates"):
    for node, update in chunk.items():
        print(f"Node {node} ← {update}")
```

- `updates` برای نمایش **پیشرفت** و لاگ مناسب‌تر است
- `values` برای بازسازی کل State در UI

---

## messages: توکن‌های مدل

```python
for chunk in graph.stream({"topic": "گربه"}, stream_mode="messages"):
    token, metadata = chunk
    if token.content:
        print(token.content, end="|", flush=True)
```

- از **هر** فراخوانی مدل داخل گراف (حتی تو در تو) توکن می‌دهد
- `metadata` شامل `langgraph_node`، `tags` و ... است

**فیلتر بر اساس Node:**

```python
if metadata["langgraph_node"] == "write_poem":
    print(token.content, end="")
```

---

## فیلتر با Tag

```python
joke_model = init_chat_model("openai:gpt-4o-mini", tags=["joke"])
internal  = init_chat_model("openai:gpt-4o-mini").with_config({"tags": ["nostream"]})

for token, meta in graph.stream(inputs, stream_mode="messages"):
    if meta["tags"] == ["joke"]:
        print(token.content, end="")
```

- Tag `nostream`: خروجی آن مدل **اصلاً** استریم نمی‌شود (مدل‌های داخلی مثل طبقه‌بند)

---

## custom: رویداد سفارشی

```python
from langgraph.config import get_stream_writer

def research(state: State):
    writer = get_stream_writer()
    writer({"progress": "۲۵٪ جستجو"})
    ...
    writer({"progress": "۱۰۰٪"})
    return {"notes": "..."}

for chunk in graph.stream(inputs, stream_mode="custom"):
    print(chunk)
```

- برای Python **قدیمی‌تر از ۳٫۱۱**: پارامتر `writer: StreamWriter` را به Node بدهید

---

## چند حالت هم‌زمان

```python
for mode, chunk in graph.stream(inputs, stream_mode=["updates", "custom"]):
    if mode == "updates":
        ...
    elif mode == "custom":
        ...
```

- با فهرست حالت‌ها، هر خروجی `(mode, chunk)` است
- کاربرد رایج: **`messages`** برای توکن + **`updates`** برای پیشرفت

---

## فرمت یکسان v2

```python
for chunk in graph.stream(inputs,
                          stream_mode=["updates", "custom"],
                          version="v2"):
    # همیشه دیکشنری: {"type": ..., "ns": ..., "data": ...}
    if chunk["type"] == "updates":
        for node, state in chunk["data"].items():
            print(node, state)
    elif chunk["type"] == "custom":
        print(chunk["data"])
```

- `version="v2"`: **همه** خروجی‌ها یک قالب یکسان دارند (نیازمند نسخه جدید LangGraph)
- بدون آن (v1): شکل خروجی به گزینه‌ها بستگی دارد

---

## Async Streaming

```python
async for chunk in graph.astream(inputs, stream_mode="messages"):
    token, meta = chunk
    print(token.content, end="")
```

- در **FastAPI** از `astream` استفاده و با **SSE** به کلاینت بفرستید
- هم‌زمانی بالا ← async

---

## Subgraph چیست؟

**گراف کامل که به‌عنوان Node در گراف دیگر استفاده می‌شود**

چرا؟
- **ماژولار‌سازی** گراف‌های بزرگ
- استفاده مجدد (مثلاً زیرگراف «تحقیق»)
- هر تیم، گراف خودش را بسازد
- **State خصوصی** برای هر زیرگراف

---

## Subgraph (۱): State مشترک

اگر زیرگراف و والد **کلید مشترک** دارند، مستقیم Node کنید:

```python
sub_builder = StateGraph(State)
sub_builder.add_node("search", search)
sub_builder.add_node("summarize", summarize)
sub_builder.add_edge(START, "search")
sub_builder.add_edge("search", "summarize")
subgraph = sub_builder.compile()

builder = StateGraph(State)
builder.add_node("research", subgraph)          # زیرگراف = Node
builder.add_edge(START, "research")
```

---

## Subgraph (۲): State متفاوت

```python
def call_subgraph(state: ParentState):
    out = subgraph.invoke({"bar": state["foo"]})     # تبدیل ورودی
    return {"foo": out["bar"]}                       # تبدیل خروجی

builder.add_node("research", call_subgraph)
```

- وقتی Schema ها **فرق** دارند، از داخل یک Node صدا بزنید و State را **تبدیل** کنید
- اجازه می‌دهد زیرگراف **State خصوصی** داشته باشد

---

## Subgraph و Checkpointer

```python
subgraph = sub_builder.compile()                     # پیش‌فرض: به ارث می‌برد
subgraph = sub_builder.compile(checkpointer=False)   # بدون حافظه (stateless)
subgraph = sub_builder.compile(checkpointer=True)    # حافظه جدا برای هر Thread
```

```python
# State داخلی زیرگراف
snap = graph.get_state(config, subgraphs=True)
sub_state = snap.tasks[0].state
```

- `interrupt()` داخل زیرگراف هم کار می‌کند؛ ازسرگیری از **Node والد** شروع می‌شود و داخل زیرگراف به Node متوقف می‌رسد

---

## Streaming زیرگراف‌ها

```python
for chunk in graph.stream(inputs, stream_mode="updates",
                          subgraphs=True, version="v2"):
    print(chunk["ns"])       # () = ریشه ؛ مسیر زیرگراف در غیر این صورت
    print(chunk["data"])
```

- `ns` (Namespace) نشان می‌دهد خروجی از کدام زیرگراف آمده
- در Studio و LangSmith، زیرگراف‌ها قابل **باز کردن** هستند

---

<!-- _class: exercise small -->

## 🧪 تمرین ۵: Streaming پیشرفت و زیرگراف

**هدف:** نمایش لحظه‌ای مراحل یک گراف با زیرگراف

1. زیرگراف `research` با دو Node (`search`، `summarize`) و `time.sleep` شبیه‌سازی کنید
2. در `search` با `get_stream_writer()` پیشرفت (۳۳٪، ۶۶٪، ۱۰۰٪) بفرستید
3. گراف والد: `plan` ← `research` (زیرگراف) ← `write`
4. اجرا با `stream_mode=["updates","custom"]` و `subgraphs=True` و `version="v2"`؛ خروجی با `ns` چاپ شود
5. یک Node با مدل واقعی اضافه کنید و با `stream_mode="messages"` توکن‌ها را فقط از Node `write` نمایش دهید

> **چالش:** با Tag `nostream` مدل طبقه‌بند را از استریم حذف کنید.
> **چالش ۲:** یک endpoint **FastAPI** با `astream` و `StreamingResponse` (SSE) بنویسید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۵

```python
import time
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.config import get_stream_writer

class State(TypedDict):
    topic: str
    notes: str
    article: str

def search(state: State):
    w = get_stream_writer()
    for p in ("33%", "66%", "100%"):
        time.sleep(0.3); w({"progress": f"جستجو {p}"})
    return {"notes": f"یادداشت‌هایی درباره {state['topic']}"}

sub = StateGraph(State)
sub.add_node("search", search)
sub.add_node("summarize", lambda s: {"notes": s["notes"] + " (خلاصه‌شده)"})
sub.add_edge(START, "search"); sub.add_edge("search", "summarize")
research = sub.compile()

b = StateGraph(State)
b.add_node("plan", lambda s: {"topic": s["topic"].strip()})
b.add_node("research", research)                       # زیرگراف
b.add_node("write", lambda s: {"article": f"مقاله: {s['notes']}"})
b.add_edge(START, "plan"); b.add_edge("plan", "research")
b.add_edge("research", "write"); b.add_edge("write", END)
graph = b.compile()

for c in graph.stream({"topic": " LangGraph "}, stream_mode=["updates", "custom"],
                      subgraphs=True, version="v2"):
    print(c["type"], c["ns"], c["data"])
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۵

**پوشش دادیم:**
- حالت‌های Streaming: `values`، `updates`، `messages`، `custom`
- فیلتر با Node و Tag، `nostream`
- فرمت v2 و `astream`
- Subgraph: دو روش اتصال، Checkpointer، Streaming

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** سیستم‌های چند-Agent

---

<!-- _class: part -->

# بخش ۷
## سیستم‌های چند-Agent

---

## چه زمانی چند Agent؟

✅ دامنه‌های **تخصصی جدا** (مالی، فنی، حقوقی)
✅ ابزار و پرامپت **خیلی زیاد** برای یک Agent
✅ **اجرای موازی** وظایف مستقل
✅ تیم‌های مختلف روی بخش‌های مختلف

⚠️ هزینه، تأخیر و **سختی دیباگ** بیشتر

> **قانون:** اول یک Agent با ابزارهای خوب؛ فقط وقتی لازم شد تقسیم کنید.

---

## معماری‌ها

| الگو | توضیح |
|---|---|
| **Network** | هر Agent با هر Agent حرف می‌زند؛ ساختار مشخص ندارد |
| **Supervisor** | یک Agent مرکزی کار را بین کارگرها پخش می‌کند |
| **Supervisor با ابزار** | زیرAgent ها به‌شکل **ابزار** در اختیار Supervisor |
| **Hierarchical** | هر تیم Supervisor دارد؛ بالاتر یک Supervisor کل |
| **Custom Workflow** | ترتیب از قبل مشخص + تصمیم‌گیری LLM در بخش‌هایی |

---

## الگوی Supervisor با ابزار

```
                 ┌─► research (Agent) ─┐
 کاربر ─► Supervisor ─► writer (Agent) ─┼─► Supervisor ─► پاسخ
                 └─► reviewer (Agent) ─┘
```

- هر زیرAgent با **پرامپت، مدل و ابزار** اختصاصی
- Supervisor تصمیم می‌گیرد **کدام** و با **چه ورودی**
- نتیجه به شکل **ToolMessage** برمی‌گردد

> الگوی پیشنهادی امروز؛ ساده و قابل ردیابی.

---

## زیرAgent به‌عنوان ابزار

```python
from langchain.agents import create_agent
from langchain.tools import tool

research_agent = create_agent(
    "openai:gpt-4o-mini", tools=[search_tool],
    system_prompt="تو محقق دقیقی؛ فقط حقایق را با منبع بگو.")

writer_agent = create_agent(
    "openai:gpt-4o-mini", tools=[],
    system_prompt="تو نویسنده‌ای؛ از یادداشت‌ها گزارش روشن بنویس.")

@tool
def research(query: str) -> str:
    """درباره یک موضوع تحقیق می‌کند و یادداشت برمی‌گرداند."""
    r = research_agent.invoke({"messages": [{"role": "user", "content": query}]})
    return r["messages"][-1].content

@tool
def write_report(notes: str) -> str:
    """از یادداشت‌ها یک گزارش کوتاه می‌نویسد."""
    r = writer_agent.invoke({"messages": [{"role": "user", "content": notes}]})
    return r["messages"][-1].content
```

---

## Supervisor

```python
supervisor = create_agent(
    model="openai:gpt-4o",
    tools=[research, write_report],
    system_prompt=(
        "تو مدیر یک تیم هستی. ابتدا research، سپس write_report را صدا بزن. "
        "پاسخ نهایی را کوتاه و فارسی بده."),
)

result = supervisor.invoke(
    {"messages": [{"role": "user", "content": "گزارشی درباره LangGraph بنویس"}]})
print(result["messages"][-1].content)
```

- توصیف ابزار (docstring) برای Supervisor **مثل پرامپت** است؛ دقیق بنویسید

---

## Handoff: واگذاری کنترل

به‌جای «برگرداندن نتیجه»، **کنترل** به Agent دیگر منتقل می‌شود:

```python
from langgraph.types import Command

def transfer_to_billing(state: State) -> Command:
    return Command(
        goto="billing_agent",
        update={"messages": [{"role": "tool", "content": "منتقل شد",
                              "tool_call_id": call_id}]},
        graph=Command.PARENT,          # از داخل زیرگراف به گراف والد
    )
```

- برای داشتن **تاریخچه معتبر**، بعد از هر `tool_call` یک ToolMessage بگذارید
- مناسب: پشتیبانی چندمرحله‌ای (عمومی ← مالی ← فنی)

---

## ارتباط و State بین Agent ها

| انتخاب | مزیت | عیب |
|---|---|---|
| **اشتراک کل پیام‌ها** | استدلال بهتر | رشد سریع زمینه و هزینه |
| **فقط نتیجه نهایی** | تمیز و ارزان | اطلاعات کمتر |
| **State خصوصی** + ورودی/خروجی مشخص | جداسازی و امنیت | طراحی بیشتر |

- نام Agent را روی پیام‌ها بگذارید تا مدل بداند چه کسی گفته
- **Context Engineering**: به هر Agent فقط آنچه لازم دارد بدهید

---

## مهاجرت از کتابخانه‌های قدیمی

- `langgraph.prebuilt.create_react_agent` ← **`create_agent`** (LangChain)
- کتابخانه جداگانه `langgraph-supervisor`: مستندات یک **راهنمای مهاجرت** به الگوی زیرAgent-به‌عنوان-ابزار دارد

> قبل از تصمیم، صفحه مهاجرت را در مستندات رسمی بخوانید.

---

## بهترین شیوه‌ها در چند-Agent

1. **مرز مسئولیت** هر Agent را روشن بنویسید
2. هر Agent ابزار **کم و مرتبط** داشته باشد
3. **سقف** تعداد گام/Agent و هزینه
4. ردیابی با LangSmith یا Langfuse از روز اول
5. **ارزیابی** مسیر: درست Agent صدا زده شد؟
6. عملیات حساس ← **تأیید انسانی**
7. با یک Supervisor و ۲ تا ۳ زیرAgent شروع کنید

---

<!-- _class: exercise small -->

## 🧪 تمرین ۶: تیم محقق و نویسنده

**هدف:** ساخت Supervisor با زیرAgent های تخصصی

1. ابزار ساختگی `search_tool(query)` (بازگرداندن چند جمله ثابت)
2. دو Agent با `create_agent`: **محقق** (با `search_tool`) و **نویسنده** (بدون ابزار)
3. هرکدام را با `@tool` به ابزار تبدیل کنید
4. Supervisor با دو ابزار بسازید و با «گزارش کوتاهی درباره LangGraph بنویس» اجرا کنید
5. پیام‌ها را چاپ کنید و دنباله ابزارها را بررسی کنید
6. یک Checkpointer اضافه و با `thread_id` یک درخواست بعدی («خلاصه‌تر کن») بدهید

> **چالش:** سومین Agent «بازبین» اضافه کنید که گزارش را نقد کند و Supervisor تا ۲ بار بازنویسی بخواهد.
> **چالش ۲:** `HumanInTheLoopMiddleware` را روی ابزار `publish` بگذارید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۶

```python
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

@tool
def search_tool(query: str) -> str:
    """جستجوی ساختگی در وب."""
    return "LangGraph یک چارچوب متن‌باز برای Agent های stateful است. Checkpointer و interrupt دارد."

research_agent = create_agent("openai:gpt-4o-mini", tools=[search_tool],
                              system_prompt="محقق دقیق: فقط از ابزار جستجو استفاده کن.")
writer_agent = create_agent("openai:gpt-4o-mini", tools=[],
                            system_prompt="نویسنده: از یادداشت‌ها گزارش ۳ جمله‌ای بنویس.")

def run(agent, text):
    return agent.invoke({"messages": [{"role": "user", "content": text}]})["messages"][-1].content

@tool
def research(query: str) -> str:
    """درباره یک موضوع تحقیق می‌کند."""
    return run(research_agent, query)

@tool
def write_report(notes: str) -> str:
    """از یادداشت‌ها گزارش کوتاه می‌نویسد."""
    return run(writer_agent, notes)

supervisor = create_agent("openai:gpt-4o", tools=[research, write_report],
                          system_prompt="ابتدا research سپس write_report؛ پاسخ نهایی فارسی.",
                          checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "team-1"}}
r = supervisor.invoke({"messages": [("user", "گزارش کوتاهی درباره LangGraph بنویس")]}, cfg)
for m in r["messages"]: m.pretty_print()
supervisor.invoke({"messages": [("user", "خلاصه‌ترش کن")]}, cfg)
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۶

**پوشش دادیم:**
- چه زمانی چند Agent لازم است
- معماری‌ها: Supervisor، Hierarchical، Network
- زیرAgent به‌عنوان ابزار با `create_agent`
- Handoff با `Command`
- اشتراک State و Context Engineering

🍽 **استراحت ناهار (۶۰ دقیقه)**

**جلسه بعد:** Durable Execution و Functional API

---

<!-- _class: part -->

# بخش ۸
## Durable Execution، Fault Tolerance و Functional API

---

## Durable Execution چیست؟

**ذخیره پیشرفت در نقاط کلیدی تا اجرا بعد از وقفه، از همان‌جا ادامه یابد**

- کارهای **طولانی** (ساعت‌ها/روزها)
- **توقف** برای انسان
- **خطا** و قطعی شبکه یا سرور
- **ری‌استارت** برنامه

سه نیازمندی:
۱. **Checkpointer** ← ۲. **`thread_id`** ← ۳. **کار پرخطر داخل Task/Node**

---

## حالت‌های Durability

```python
graph.stream({"input": "test"}, durability="sync")
```

| حالت | رفتار | مصالحه |
|---|---|---|
| `"exit"` | فقط **پایان** اجرا ذخیره می‌شود | سریع‌ترین؛ حالت میانی و `interrupt` از دست می‌رود |
| `"async"` | ذخیره **هم‌زمان با** گام بعدی | تعادل؛ ریسک کوچک از دست رفتن Checkpoint هنگام Crash |
| `"sync"` | ذخیره **قبل از** گام بعدی | **بیشترین دوام**؛ بیشترین سربار |

---

## ازسرگیری: از کجا شروع می‌شود؟

کار **از همان خط** ادامه نمی‌یابد؛ از یک **نقطه شروع** بازپخش می‌شود:

| ساختار | نقطه شروع بعد از وقفه |
|---|---|
| **StateGraph** | **ابتدای Node** که اجرا متوقف شد |
| **Subgraph** | Node والد که زیرگراف را صدا زد؛ داخل آن همان Node متوقف |
| **Functional API** | **ابتدای entrypoint** (Task های کامل‌شده دوباره اجرا **نمی‌شوند**) |

```python
# بازیابی بعد از خطا: همان thread_id و ورودی None
graph.invoke(None, {"configurable": {"thread_id": "job-77"}})
```

---

## Determinism و Idempotency

۱. **اثر جانبی** (HTTP، ایمیل، نوشتن DB) را داخل **Task یا Node جدا** بگذارید
۲. اگر یک Node چند اثر جانبی دارد، **هرکدام Task جدا**
۳. اثر جانبی **idempotent** باشد: کلید یکتا (idempotency key) یا بررسی وجود نتیجه
۴. کار **غیرقطعی** (زمان، تصادفی) را در Task بگذارید تا بازپخش، نتیجه قبلی را بگیرد

```python
# ❌ در Node معمولی، با هر ازسرگیری دوباره اجرا می‌شود
text = requests.get(state["url"]).text[:100]
```

---

## RetryPolicy

```python
from langgraph.types import RetryPolicy

builder.add_node(
    "call_api", call_api,
    retry_policy=RetryPolicy(max_attempts=3),
)
```

| پارامتر | پیش‌فرض |
|---|---|
| `max_attempts` | ۳ |
| `initial_interval` | ۰٫۵ ثانیه |
| `backoff_factor` | ۲٫۰ |
| `max_interval` | ۱۲۸ ثانیه |
| `jitter` | `True` |
| `retry_on` | استثناهای قابل تلاش مجدد |

---

## retry_on سفارشی

```python
from langgraph.types import RetryPolicy, default_retry_on

def custom_retry_on(exc: BaseException) -> bool:
    if isinstance(exc, MyValidationError):
        return False                      # خطای منطقی؛ تلاش مجدد بی‌فایده
    return default_retry_on(exc)

builder.add_node("call_api", call_api,
                 retry_policy=RetryPolicy(max_attempts=3, retry_on=custom_retry_on))
```

- فقط خطاهای **گذرا** (شبکه، Rate Limit، 5xx) را Retry کنید
- خطای **ورودی/منطق** را Retry نکنید

---

## Timeout

```python
from datetime import timedelta
from langgraph.types import TimeoutPolicy

builder.add_node("call_model", call_model, timeout=60)
builder.add_node("call_model", call_model, timeout=timedelta(minutes=2))
builder.add_node("call_model", call_model,
                 timeout=TimeoutPolicy(run_timeout=120, idle_timeout=30))
```

⚠️ Timeout فقط روی **Node های async** اعمال می‌شود؛ روی Node sync هنگام `compile` خطا می‌دهد.

---

## Error Handler

بعد از **اتمام تلاش‌های مجدد**، یک Node جبرانی اجرا می‌شود:

```python
from langgraph.errors import NodeError
from langgraph.types import Command, RetryPolicy

def payment_error_handler(state: State, error: NodeError) -> Command:
    return Command(
        update={"status": f"جبران شد: {error.error}"},
        goto="finalize",
    )

builder.add_node(
    "charge_payment", charge_payment,
    retry_policy=RetryPolicy(max_attempts=3, retry_on=ConnectionError),
    error_handler=payment_error_handler,
)
```

بدون Handler، استثنا بالا می‌رود و **کل اجرا شکست** می‌خورد.

---

## تنظیمات پیش‌فرض همه Node ها

```python
graph = (
    StateGraph(State)
    .set_node_defaults(
        retry_policy=RetryPolicy(max_attempts=3),
        timeout=TimeoutPolicy(run_timeout=30),
        error_handler=default_handler,
    )
    .add_node("a", node_a)
    .add_node("b", node_b, retry_policy=RetryPolicy(max_attempts=5))   # بازنویسی
    .add_edge(START, "a")
    .compile()
)
```

- تنظیم هر Node بر پیش‌فرض **غلبه** می‌کند

---

## الگوی تحمل خطا در Agent

| لایه | راهکار |
|---|---|
| **مدل** | `max_retries`، Fallback به مدل دیگر |
| **ابزار** | Retry، Timeout، پیام خطای قابل فهم برای مدل |
| **گراف** | `RetryPolicy` + `error_handler` |
| **اجرا** | Checkpointer + `durability` مناسب |
| **حلقه** | `recursion_limit` و شمارنده تلاش |
| **انسان** | `interrupt` برای موارد غیرقابل‌حل |

---

## Functional API چیست؟

**همان قابلیت‌های Persistence، `interrupt` و Streaming، با سبک «کد معمولی پایتون»** (بدون ساخت گراف)

```python
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver

@task
def is_even(n: int) -> bool:
    return n % 2 == 0

@entrypoint(checkpointer=InMemorySaver())
def workflow(inputs: dict) -> bool:
    return is_even(inputs["number"]).result()

cfg = {"configurable": {"thread_id": "1"}}
workflow.invoke({"number": 4}, cfg)          # True
```

---

## Task های موازی

```python
@task
def fetch(url: str) -> str:
    return requests.get(url).text

@entrypoint(checkpointer=InMemorySaver())
def crawl(urls: list[str]):
    futures = [fetch(u) for u in urls]              # همه هم‌زمان شروع می‌شوند
    return [f.result() for f in futures]            # بعد نتایج را بگیرید
```

- هر `task(...)` یک **Future** برمی‌گرداند؛ `.result()` منتظر نتیجه می‌ماند
- نتیجه Task ها **ذخیره** می‌شود: در ازسرگیری دوباره اجرا **نمی‌شوند**

---

## interrupt در Functional API

```python
from langgraph.types import interrupt, Command

@entrypoint(checkpointer=InMemorySaver())
def review(topic: str):
    draft = write_draft(topic).result()                 # Task
    feedback = interrupt({"draft": draft, "ask": "بازخورد؟"})
    return revise(draft, feedback).result()

cfg = {"configurable": {"thread_id": "r1"}}
r = review.invoke("LangGraph", cfg)                     # متوقف
print(r["__interrupt__"])
review.invoke(Command(resume="کوتاه‌تر کن"), cfg)       # ادامه
```

- `write_draft` دوباره اجرا **نمی‌شود** (Task ذخیره شده)؛ فقط ادامه می‌یابد

---

## حافظه: previous و entrypoint.final

```python
@entrypoint(checkpointer=InMemorySaver())
def accumulate(n: int, *, previous: int | None) -> entrypoint.final[int, int]:
    previous = previous or 0
    total = previous + n
    return entrypoint.final(value=previous, save=total)
```

- `previous`: مقدار ذخیره‌شده **اجرای قبلی** در همان Thread
- `entrypoint.final(value=..., save=...)`: مقدار **بازگشتی** با مقدار **ذخیره‌شده** جدا باشد

---

## Retry و Cache در Task

```python
from langgraph.types import RetryPolicy, CachePolicy
from langgraph.cache.memory import InMemoryCache

@task(retry_policy=RetryPolicy(retry_on=ValueError))
def get_info(): ...

@task(cache_policy=CachePolicy(ttl=120))
def embed(text: str): ...

@entrypoint(cache=InMemoryCache())
def workflow(...): ...
```

- Timeout فقط روی Task و entrypoint **async** معتبر است

---

## Graph API یا Functional API؟

| | Graph API | Functional API |
|---|---|---|
| ساختار | صریح (Node/Edge) | کد پایتون با `if/for` |
| **تجسم** گراف | ✅ عالی | ❌ |
| State | صریح، Reducer | **ضمنی** (متغیرهای محلی) |
| تغییر کد موجود | بازنویسی | **حداقل** (دکوراتور) |
| مناسب | جریان پیچیده، ردیابی بصری | منطق ساده‌ی کدی، تبدیل سریع |

> می‌توانید در یک برنامه **هر دو** را ترکیب کنید.

---

<!-- _class: exercise small -->

## 🧪 تمرین ۷: تحمل خطا و Workflow پایدار

**بخش الف: Graph API**
1. Node `flaky_api`: دو بار اول `ConnectionError`، بار سوم موفق؛ با `RetryPolicy(max_attempts=5)`
2. Node `payment`: همیشه خطا؛ با `RetryPolicy(max_attempts=2)` و `error_handler` به `finalize`
3. اجرا کنید و `logs` را چاپ کنید

**بخش ب: Functional API**
4. `entrypoint` با دو Task (`fetch` موازی) و یک `interrupt` تأیید
5. اجرا ← توقف ← ازسرگیری؛ با شمارنده ثابت کنید Task ها دوباره اجرا **نشدند**

> **چالش:** با `durability="sync"` و `SqliteSaver` وسط اجرا برنامه را `kill` کنید و با `invoke(None, ...)` ادامه دهید.

⏱ ۶۰ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۷ (بخش الف)

```python
from operator import add
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy, Command
from langgraph.errors import NodeError

class State(TypedDict):
    result: str
    logs: Annotated[list[str], add]

calls = {"n": 0}

def flaky_api(state: State):
    calls["n"] += 1
    if calls["n"] < 3:
        raise ConnectionError("شبکه قطع بود")
    return {"result": "ok", "logs": [f"flaky موفق شد (تلاش {calls['n']})"]}

def payment(state: State):
    raise ConnectionError("سرویس پرداخت پایین است")

def handler(state: State, error: NodeError) -> Command:
    return Command(update={"result": f"جبران: {error.error}", "logs": ["error_handler"]},
                   goto="finalize")

fast = RetryPolicy(max_attempts=5, initial_interval=0.1, retry_on=ConnectionError)
b = StateGraph(State)
b.add_node("flaky_api", flaky_api, retry_policy=fast)
b.add_node("payment", payment, retry_policy=RetryPolicy(max_attempts=2, initial_interval=0.1,
           retry_on=ConnectionError), error_handler=handler)
b.add_node("finalize", lambda s: {"logs": ["finalize"]})
b.add_edge(START, "flaky_api"); b.add_edge("flaky_api", "payment")
b.add_edge("finalize", END)
print(b.compile().invoke({}))
```

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۷ (بخش ب)

```python
from langgraph.func import entrypoint, task
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

runs = {"fetch": 0}

@task
def fetch(url: str) -> str:
    runs["fetch"] += 1
    return f"صفحه {url}"

@entrypoint(checkpointer=InMemorySaver())
def workflow(urls: list[str]):
    futures = [fetch(u) for u in urls]
    pages = [f.result() for f in futures]
    ok = interrupt({"question": "ادامه دهیم؟", "count": len(pages)})
    return {"pages": len(pages), "approved": ok}

cfg = {"configurable": {"thread_id": "wf-1"}}
r = workflow.invoke(["a.com", "b.com"], cfg)
print(r["__interrupt__"], runs)                 # {'fetch': 2}

print(workflow.invoke(Command(resume=True), cfg), runs)   # fetch هنوز 2 است ✅
```

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۷

**پوشش دادیم:**
- Durable Execution، حالت‌های `durability`، نقطه ازسرگیری
- Idempotency و Task برای اثرهای جانبی
- `RetryPolicy`، `TimeoutPolicy`، `error_handler`، `set_node_defaults`
- Functional API: `entrypoint`، `task`، `interrupt`، `previous`

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** تست و استقرار

---

<!-- _class: part -->

# بخش ۹
## تست، استقرار و Production

---

## تست گراف‌ها

```bash
pip install -U pytest
```

```python
import pytest
from langgraph.checkpoint.memory import InMemorySaver

@pytest.fixture
def graph():
    return builder.compile(checkpointer=InMemorySaver())   # builder از ماژول شما

def test_full_flow(graph):
    cfg = {"configurable": {"thread_id": "t1"}}
    out = graph.invoke({"text": "خطا در ورود"}, cfg)
    assert out["category"] == "tech"
```

- **Checkpointer تازه** برای هر تست (Fixture)؛ از `thread_id` یکتا استفاده کنید
- `builder` را **Compile‌نشده** نگه دارید تا هر تست گراف جدا بسازد

---

## تست یک Node

```python
def test_normalize_only(graph):
    out = graph.nodes["normalize"].invoke({"text": "  Hello  "})
    assert out["text"] == "hello"
```

- فقط همان Node اجرا می‌شود؛ **Checkpointer نادیده** گرفته می‌شود

**اجرای بخشی از گراف:**

```python
graph.update_state(cfg, {"text": "x"}, as_node="normalize")   # فرض کن این Node انجام شد
result = graph.invoke(None, cfg, interrupt_after="classify")  # تا classify
assert result["category"] == "general"
```

---

## تست بدون مدل واقعی

```python
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

fake = GenericFakeChatModel(messages=iter([AIMessage(content="پاسخ ثابت")]))
```

- مدل ساختگی ← تست **سریع، رایگان، قطعی**
- منطق گراف (مسیر، Reducer، HITL) را بدون مدل تست کنید
- پاسخ واقعی مدل را در **ارزیابی** (Langfuse/LangSmith Experiment) بسنجید، نه Unit Test

---

## تست HITL

```python
from langgraph.types import Command

def test_refund_flow(graph):
    cfg = {"configurable": {"thread_id": "r1"}}
    r = graph.invoke({"amount": 500}, cfg)
    assert "__interrupt__" in r                           # متوقف شد
    final = graph.invoke(Command(resume=False), cfg)
    assert final["status"] == "rejected"
```

- **هر دو مسیر** (تأیید و رد) را تست کنید
- تست Idempotency: ازسرگیری، اثر جانبی را **تکرار** نمی‌کند

---

## سرور توسعه: langgraph dev

```bash
pip install -U "langgraph-cli[inmem]"           # نیاز به Python ≥ 3.11
langgraph new my-app --template new-langgraph-project-python
cd my-app && pip install -e .
langgraph dev
```

| آدرس | کاربرد |
|---|---|
| `http://127.0.0.1:2024` | API |
| `http://127.0.0.1:2024/docs` | مستندات API |
| `smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024` | **Studio** |

- Safari: `langgraph dev --tunnel`
- نام Agent ها در `langgraph.json` تعریف می‌شود

---

## langgraph.json

```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./src/agent.py:graph"
  },
  "env": ".env"
}
```

- `graphs`: نام ← مسیر متغیر گراف (Compile‌شده)
- در **Agent Server** نیازی به تنظیم دستی Checkpointer/Store نیست؛ پایداری خودکار است

---

## فراخوانی از کلاینت

```python
from langgraph_sdk import get_sync_client

client = get_sync_client(url="http://localhost:2024")

for chunk in client.runs.stream(
    None,                                   # بدون Thread (اجرای تک‌بار)
    "agent",                                # نام Assistant در langgraph.json
    input={"messages": [{"role": "human", "content": "LangGraph چیست؟"}]},
    stream_mode="messages-tuple",
):
    print(chunk.event, chunk.data)
```

- نسخه async: `get_client` و `async for`
- REST: `POST /runs/stream`

---

## LangSmith Studio

- **تصویرسازی** گراف و اجرای گام‌به‌گام
- ویرایش **State** و ازسرگیری
- تنظیم **Breakpoint** ها
- بازپخش از Checkpoint (Time Travel بصری)
- مشاهده Trace هر Node

> برای دیباگ Agent پیچیده، Studio بزرگ‌ترین صرفه‌جویی زمان است.

---

## استقرار

| روش | توضیح |
|---|---|
| **LangSmith Deployment (Agent Server)** | مدیریت‌شده؛ Persistence، صف، Streaming، Cron آماده |
| **Self-host Agent Server** | ایمیج Docker با `langgraph` CLI |
| **سرویس خودتان** (FastAPI) | کنترل کامل؛ Checkpointer/Store با Postgres |

اگر خودتان سرو می‌کنید:
- `AsyncPostgresSaver` و `astream` + **SSE**
- Connection Pool
- صف کار برای Run های طولانی

---

## مشاهده‌پذیری

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=...
```

**Langfuse (جایگزین متن‌باز):**

```python
from langfuse.langchain import CallbackHandler

handler = CallbackHandler()
graph.invoke(inputs, config={"callbacks": [handler],
                             "configurable": {"thread_id": "t1"}})
```

- هر Node، فراخوانی مدل و ابزار یک Span است
- `thread_id` را در metadata بگذارید تا Trace ها به گفتگو وصل شوند

---

## چک‌لیست Production

- ☑ **Postgres** برای Checkpointer و Store (نه InMemory)
- ☑ `thread_id` ساختاریافته و **کمتر از ۲۵۵** کاراکتر
- ☑ **رمزنگاری** Checkpoint ها و سیاست **پاک‌سازی**
- ☑ `recursion_limit`، Timeout و سقف هزینه
- ☑ `RetryPolicy` و `error_handler` روی Node های بیرونی
- ☑ اثرهای جانبی **idempotent**
- ☑ **تأیید انسانی** برای عملیات حساس
- ☑ ردیابی و **ارزیابی** مداوم
- ☑ **تست** مسیرها، HITL و ازسرگیری

---

## تغییر Schema در سیستم زنده

- Thread های قدیمی با **State قدیمی** ذخیره شده‌اند
- تغییرات **سازگار**: افزودن کلید اختیاری با مقدار پیش‌فرض
- تغییرات **ناسازگار**: حذف/تغییر نوع کلید ← **مهاجرت** یا Thread جدید
- Node ها را طوری بنویسید که با کلید **غایب** هم کار کنند (`state.get(...)`)
- Schema را **نسخه‌گذاری** و قبل از استقرار با Thread های قدیمی تست کنید

---

## مهاجرت از نسخه‌های قدیمی

| قدیمی | جدید |
|---|---|
| `langgraph.prebuilt.create_react_agent` | `create_agent` (LangChain) |
| `config_schema` / `config["configurable"]` برای داده ثابت اجرا | `context_schema` + `Runtime.context` |
| `checkpoint_during` | `durability="exit" / "async" / "sync"` |
| سبک‌های قدیمی `MemorySaver` | `InMemorySaver` |
| خروجی stream بسته به گزینه‌ها | `version="v2"` (قالب یکسان) |

> قبل از ارتقا، **راهنمای مهاجرت رسمی** LangGraph v1 را بخوانید.

---

## بهترین شیوه‌ها (خلاصه)

1. **گراف را بکشید** پیش از کد
2. State را **کوچک و خام** نگه دارید
3. هر Node **یک کار**؛ اثر جانبی را جدا کنید
4. **Reducer** برای هر کلید مشترک
5. از ساده شروع کنید: `create_agent` ← گراف دستی ← چند-Agent
6. `interrupt` برای تصمیم‌های پرریسک
7. Checkpointer **Postgres** + `thread_id` منظم
8. **تست + ارزیابی + ردیابی** از روز اول

---

<!-- _class: exercise -->

## 🧪 تمرین ۸: تست و اجرای سرور محلی

**هدف:** آماده‌سازی گراف برای تحویل

1. گراف تمرین ۱ یا ۴ را در یک پکیج بگذارید: `builder` در `graph.py`، تست در `test_graph.py`
2. سه تست بنویسید: مسیر کامل، تست یک Node با `graph.nodes[...]`، تست HITL (تأیید و رد)
3. تست را با `pytest -q` اجرا کنید
4. `langgraph.json` بسازید و `langgraph dev` را اجرا کنید
5. در Studio گراف را ببینید و یک اجرا انجام دهید
6. با `langgraph_sdk` از پایتون همان گراف را صدا بزنید

> **چالش:** تست Idempotency: ازسرگیری، شمارنده اثر جانبی را افزایش ندهد.
> **چالش ۲:** در Studio یک `interrupt` را از UI ازسر بگیرید و Fork بزنید.

⏱ ۴۵ دقیقه

---

<!-- _class: exercise small -->

## ✅ راه‌حل تمرین ۸

```python
# test_graph.py
import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from graph import builder                      # StateGraph کامپایل‌نشده

@pytest.fixture
def graph():
    return builder.compile(checkpointer=InMemorySaver())

def test_full_flow(graph):
    out = graph.invoke({"text": "  خطا در ورود  "}, {"configurable": {"thread_id": "t1"}})
    assert out["category"] == "tech"

def test_single_node(graph):
    assert graph.nodes["normalize"].invoke({"text": "  Hi "})["text"] == "hi"

def test_hitl(graph):                           # اگر گراف تأیید دارد
    cfg = {"configurable": {"thread_id": "t2"}}
    assert "__interrupt__" in graph.invoke({"amount": 500}, cfg)
    assert graph.invoke(Command(resume=False), cfg)["status"] == "rejected"
```

```json
{ "dependencies": ["."], "graphs": { "agent": "./graph.py:graph" }, "env": ".env" }
```

در `graph.py` علاوه بر `builder`، یک متغیر `graph = builder.compile()` برای سرور تعریف کنید.

---

<!-- _class: endsession -->
<!-- _paginate: false -->

# ⏸ پایان جلسه ۸

**پوشش دادیم:**
- تست Node، گراف و HITL با `pytest` و مدل ساختگی
- `langgraph dev`، `langgraph.json`، Studio، SDK
- استقرار و مشاهده‌پذیری
- چک‌لیست Production، تغییر Schema، مهاجرت

☕ **استراحت ۱۵ دقیقه‌ای**

**جلسه بعد:** پروژه نهایی

---

<!-- _class: day -->

# 🏁 پروژه نهایی (Capstone)

**دستیار پشتیبانی هوشمند با تأیید انسانی**

گروه‌های ۲ تا ۳ نفره • ۹۰ تا ۱۲۰ دقیقه

(می‌توانید پروژه نهایی دوره LangChain را با LangGraph بازسازی کنید)

---

<!-- _class: exercise -->

## 🏁 صورت پروژه

سیستمی با **LangGraph** بسازید که:

1. **Routing:** درخواست را به یکی از مسیرهای فنی/مالی/عمومی هدایت کند (Structured Output)
2. **Multi-Agent:** حداقل دو زیرAgent تخصصی (مثلاً RAG مستندات و وضعیت سفارش)
3. **Memory:** Checkpointer برای گفتگو و **Store** برای ترجیحات کاربر
4. **Human-in-the-loop:** بازپرداخت و ایجاد تیکت فقط با **تأیید** انسان (`interrupt`)
5. **Streaming:** پیشرفت مراحل و توکن‌های پاسخ نمایش داده شود
6. **Fault Tolerance:** `RetryPolicy` و `error_handler` روی Node های بیرونی
7. **Time Travel:** یک اجرا را Replay و Fork کنید و تفاوت را توضیح دهید
8. **تست:** حداقل ۴ تست `pytest` (مسیر، Node، تأیید، رد)
9. **اجرا:** `langgraph dev` و نمایش در Studio

---

<!-- _class: exercise small -->

## 🏁 معیار ارزیابی پروژه

| معیار | امتیاز |
|---|---|
| طراحی گراف و State (Reducer، Schema) | ۱۵ |
| Routing و Multi-Agent | ۱۵ |
| Memory: Checkpointer و Store | ۱۰ |
| Human-in-the-loop (درست و ایمن) | ۱۵ |
| Streaming | ۵ |
| تحمل خطا و Idempotency | ۱۰ |
| تست‌ها | ۱۰ |
| سرور محلی و Studio | ۵ |
| ارائه و توضیح تصمیم‌ها | ۱۵ |

> **امتیاز اضافه:** Postgres Checkpointer، ردیابی با Langfuse/LangSmith، ارزیابی با Dataset، یا Functional API برای یکی از بخش‌ها

---

## 🏁 قالب ارائه (۱۰ دقیقه)

۱. نمودار گراف و دلیل طراحی (۲ دقیقه)
۲. دمو: مسیر عادی و مسیر با تأیید انسانی (۳ دقیقه)
۳. دمو: خطا و بازیابی، یا Time Travel (۲ دقیقه)
۴. بزرگ‌ترین چالش و راه‌حل (۲ دقیقه)
۵. گام بعدی (۱ دقیقه)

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

- مستندات رسمی: **docs.langchain.com** (بخش LangGraph)
- مرجع API: **reference.langchain.com/python/langgraph**
- مخزن GitHub: `langchain-ai/langgraph`
- LangChain Academy: دوره‌های رایگان LangGraph
- راهنمای مهاجرت LangGraph v1 و LangChain v1

> API ها سریع تغییر می‌کنند؛ برای جزئیات، نسخه جاری مستندات را ببینید.

---

<!-- _class: lead -->
<!-- _paginate: false -->

# 🎓 خلاصه

Node ← State ← Edge ← Checkpoint ← interrupt ← Stream ← Subgraph ← Multi-Agent ← Durable ← Production

## سؤال دارید؟

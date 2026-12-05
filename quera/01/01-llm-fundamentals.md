---
marp: true
author: Quera Agentic AI Bootcamp
date: MMMM dd, YYYY
paging: Session 1 - Slide %d / %d
---

# Quera Agentic AI Bootcamp
## Session 1: From `curl` to a Configured LLM App

LLM capabilities + Model selection + Tokens/Cost/Latency + APIs + Params

> Today: we start with the simplest possible LLM call,
> break it, then fix it — until we earn LangChain.

---

# What we will build today

- A tiny Q&A bot over `gpt-6-luna`
- V1: raw HTTP with `requests`
- V2: OpenAI SDK — better, still locked-in
- V3: LangChain `ChatOpenAI` + `init_chat_model` — portable + observable

---

# Agenda — Session 1

1. Mental model + tokens (text → IDs → cost/limits)
2. LLM capabilities and limitations
3. Model selection: quality, context, cost, latency
4. LLM APIs: raw HTTP → pain → SDK → LangChain
5. Sampling, reasoning, and other call parameters

Lab at the end: compare 3 models on the same prompt.

---

# Mental model: LLM = stateless text function

```
tokens_in (prompt + history) -> P(next token) -> tokens_out
```

- No side effects. No memory.
- Everything "agentic" we add later (memory, tools, loops)
  is scaffolding around this function.

---

# Problem: models only speak 0 and 1

A neural net cannot read "What is Quera?" as characters.
It needs numbers.

Naive idea: one ID per word in the language.
Fails — languages have too many words, typos, compounds, code.

---

# Tokens — the bridge from text to numbers

Tokenizer = a fixed dictionary: text chunk ↔ integer ID.

```
"tokenization" -> ["token", "ization"] -> [1234, 5678] -> vectors of 0/1s
```

- Dictionary is finite — not every word has its own entry
- Unknown / rare words get split into several known pieces (subwords)
- Common words often = one token; long/rare words = many tokens
- Same text → different token IDs depending on which tokenizer the model uses

---

# Cost math — priced per 1M tokens

Providers quote prices per million tokens, not per request.

Example: `gpt-6-luna` (check the price page — changes fast):

| Kind | ~Price / 1M tokens |
| ---- | ------------------ |
| Input | $0.10 |
| Output | $0.50 |
| Cached input | $0.01 |

---

# Cached tokens — why they are cheaper

If the same prompt prefix repeats across calls (system prompt, long docs,
tool schemas), the provider can reuse work it already did on that prefix.

- Those reused tokens are billed as cached input — much cheaper than
  fresh input (Luna: ~$0.01 vs $0.10 per 1M)
- Only the prefix can cache; the new / changing tail is billed normally
- Tip: put stable text first, variable user text last, so more of the
  request hits the cache

---

# Counting tokens

Use the model's tokenizer — don't guess from word counts.

Common libraries:

- `tiktoken` — OpenAI models
- Hugging Face `tokenizers` / `AutoTokenizer` — most open-weight models
- Provider SDKs / `response.usage` — count after the call

Open-weight: tokenizer ships with the model → count locally before you call.
Closed-weight: some publish a counting lib (e.g. `tiktoken`); others only
return usage in the API response. Always match the tokenizer to the model.

---

# Input / output token limits

Check the model card:

- Input / context limit — max tokens the model can read in one request
  (prompt + history + tools must fit)
- Output / max completion limit — max tokens it can generate in one reply

Blow the input limit → error or truncation.
Hit the output limit → answer cuts off mid-sentence.

---

# LLM capabilities — vs traditional ML

Traditional ML: collect data → train/fine-tune → ship one task.
LLMs flip that:

- No new training per task — prompt / few-shot instead of labeled datasets
- Vast pretrained knowledge — language, code, facts baked in
- Large context window — pack docs, history, tools into one call
- One model, many jobs — classify, extract, write, reason with the same API
- Natural language interface — instructions in English, not feature engineering
- Understands context — meaning and intent, not brittle keyword matching
- Structured output — JSON / schemas the rest of your code can trust

Demo: same model, 3 jobs — summarize, extract, generate. No retrain.

---

# LLM limitations — what will bite you

- Hallucination: fluent + confident + wrong
- Knowledge cutoff: no idea about today without tools
- No persistent memory: each call is stateless
- Latency: TTFT + generation time — UX and timeouts suffer
- Cost: every token costs money; long context adds up fast
- Hard to deploy locally: big models need GPUs
- Privacy: prompts and data often leave your network
- Misunderstands commands when context is thin or ambiguous
- Harmful content: can generate unsafe or biased output
- Misuse: phishing, scams, spam, jailbreaks if left unchecked

Rule: never trust, always verify — schemas, tools, traces.

---

# Model selection — the 4 dials

| Dial | Question to ask |
| ---- | --------------- |
| Quality | Can it follow instructions + tools reliably? |
| Context | Does my prompt + history fit? (Luna: 1.05M, plenty) |
| Cost | $ per 1M in/out tokens? Cacheable? |
| Latency | TTFT + tokens/sec for UX? Streaming? |

Cheap + fast + smart: pick two. Then measure.

---

# Performance metrics

How fast an LLM call feels and scales:

- TTFT (time to first token) — request sent → first output token.
  Includes queueing + prompt prefill + network. Streaming UX hinge.
- TPOT / ITL — time per output token / inter-token latency.
  Average gap between tokens after the first. How smooth the stream feels.
- E2E latency — full request → last token.
  `E2E ≈ TTFT + generation_time`. What batch / non-streaming users wait for.
- Tokens/sec (throughput)
  - Per user ≈ how fast *your* reply streams
  - System-wide = total output tokens / wall time across concurrent requests
- Requests/sec (RPS) — completed calls per second under load
- Percentiles (p50 / p95 / p99) — average lies; tail latency is what users feel

Longer prompts raise TTFT. More concurrent users raise system TPS until
the GPU saturates, then per-user speed drops.

---

# Problem: call an LLM with the least code

```python
import os, requests

resp = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
    json={
        "model": "gpt-6-luna",
        "messages": [{"role": "user", "content": "What is Quera?"}],
    },
    timeout=30,
)
print(resp.json()["choices"][0]["message"]["content"])
```

---

# What the API actually returns (raw JSON)

Shape from OpenAI chat completions (fields still used in practice):

```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1741569952,
  "model": "gpt-6-luna",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Quera is an online programming community."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 18,
    "completion_tokens": 24,
    "total_tokens": 42,
    "prompt_tokens_details": { "cached_tokens": 0 },
    "completion_tokens_details": { "reasoning_tokens": 0 }
  }
}
```

`choices[0].message.content` = answer.
`finish_reason`: `stop` | `length` | `tool_calls` | `content_filter`.
`usage` = cost math (incl. cache + reasoning breakdown when present).

---

# It works. So what's wrong?

1. Provider lock-in — different URL, auth, payload, param names per vendor
2. No retries — you own 429 / 5xx / backoff / `Retry-After` yourself
3. Easy to miss timeouts + status checks — silent hangs and raw `resp.text`
4. Fragile parsing — `dict["choices"][0]["message"]["content"]` breaks on rename
5. Streaming is painful — parse SSE line-by-line; SDKs yield deltas
6. Prompt hardcoded inline — no templates, reuse, or versioning

---

# Problem: switching providers = rewrite

OpenAI vs Anthropic vs Gemini vs local Ollama:

- Different base URLs, keys, param names (`max_tokens` vs `maxTokens`)
- Different message roles and tool formats
- Your `requests` code forks on day 2

We need one interface, many backends.

---

# Fix 1: OpenAI SDK (better, not portable)

```python
from openai import OpenAI

client = OpenAI()  # reads OPENAI_API_KEY
resp = client.chat.completions.create(
    model="gpt-6-luna",
    messages=[{"role": "user", "content": "What is Quera?"}],
    temperature=0.2,
    max_tokens=300,
)
print(resp.choices[0].message.content)
print(resp.usage)  # prompt/completion/total tokens
```

Win: retries, types, errors. Loss: still OpenAI-only.

---

# Fix 2: LangChain chat models (portable)

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-6-luna", temperature=0.2, max_tokens=300)
msg = llm.invoke("What is Quera?")
print(msg.content)
print(msg.usage_metadata)  # input/output/total tokens
```

Docs: https://docs.langchain.com/oss/python/langchain/models

Why this wins:

- Same `.invoke()` for 50+ providers
- Returns `AIMessage`, not dict — `.content`, `.usage_metadata`, `.tool_calls`
- Built-in retries, timeouts, callbacks, tracing hooks

---

# Chat model methods (LangChain)

Three primary invocation methods
(docs: https://docs.langchain.com/oss/python/langchain/models):

```python
# invoke — one call, one full AIMessage when done
msg = llm.invoke("What is Quera?")

# stream — yield AIMessageChunk as tokens arrive
for chunk in llm.stream("What is Quera?"):
    print(chunk.content, end="", flush=True)

# batch — many independent prompts in parallel (client-side)
msgs = llm.batch(["Summarize X", "Extract Y", "Classify Z"])
```

Also useful later:

- `ainvoke` / `astream` / `abatch` — async variants
- `batch_as_completed` — yield each result as it finishes
- `bind_tools([...])` — tool calling (Session 3)
- `with_structured_output(Schema)` — typed JSON (Session 2)

Same methods on `ChatOpenAI` and on models from `init_chat_model`.

---

# Fix 2b: `init_chat_model` — switch by string

```python
from langchain.chat_models import init_chat_model

# same code, different backend:
# model = init_chat_model("gpt-6-luna")  # our bootcamp default
# model = init_chat_model("gpt-6-sol")   # stronger, pricier sibling
# model = init_chat_model("anthropic:claude-sonnet-4-6")
# model = init_chat_model("ollama:llama3.1", model_provider="ollama")

model = init_chat_model("gpt-6-luna", temperature=0.2)
print(model.invoke("Say hi in one line.").content)
```

One-line provider switch. This is how we avoid lock-in.

---

# Sampling: temperature, top_p, top_k

How the next token is picked:

- `temperature`: 0.0 = greedy/deterministic, 0.2 = factual work,
  0.7-1.0 = brainstorming. Start at 0-0.2 for bootcamp tasks.
- `top_p` (nucleus): only sample from top-p probability mass.
  e.g. `top_p=0.9` = diverse but sane. Don't tune with temperature together —
  pick one knob (we pick temperature).
- `top_k`: only consider top-k tokens. Mostly for open models.
  OpenAI-style APIs often ignore it.

```python
factual = ChatOpenAI(model="gpt-6-luna", temperature=0.0)
ideas = ChatOpenAI(model="gpt-6-luna", temperature=0.8, top_p=0.95)
```

Rule: change one knob at a time, keep it in config, note it in evals.

---

# Thinking / reasoning option

Some models support a reasoning mode: think before answering.
More thinking = better math/tools/planning, but slower + pricier.

```python
# passthrough — ChatOpenAI forwards extra params to the API
llm_fast = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none")
llm_smart = ChatOpenAI(model="gpt-6-luna", reasoning_effort="medium")
# levels: none / low / medium / high (names follow OpenAI API)

llm_smart.invoke("243 * 17 + 512 = ? Show steps.")
```

When to use what:

- `none`: classification, extraction, chat — cheap + fast
- `low/medium`: tool routing, multi-step agents (our Session 3-4 default)
- `high`: hard math, long plans — then cache or distill the result

Thinking tokens cost output price. Budget them like `max_tokens`.

---

# More call parameters (beyond sampling)

Useful knobs on chat-completions-style APIs:

| Param | What it does |
| ----- | ------------ |
| `max_tokens` / `max_completion_tokens` | Cap output (+ reasoning) length / cost |
| `stop` | Stop sequences — cut generation early |
| `seed` | Best-effort repeatable sampling |
| `n` | How many completions to return |
| `stream` | Stream token deltas instead of one blob |
| `presence_penalty` | Penalize tokens already present → new topics |
| `frequency_penalty` | Penalize frequent tokens → less repetition |
| `logit_bias` | Boost / ban specific token IDs |
| `response_format` | Force `text` / `json_object` / `json_schema` |
| `timeout` / `max_retries` | Client-side (SDK / LangChain), not model math |

Not every model honors every param (reasoning models often drop `stop`
/ some penalties). Prefer `max_completion_tokens` on newer OpenAI APIs.

---

# Error handling preview (full in Session 4)

- `429` rate limit -> backoff + retry (SDK does this)
- `400` bad request -> your prompt/tools are wrong, don't retry blindly
- Timeout -> shorten prompt, lower `max_tokens`, stream
- Wrong output shape -> validate, retry with fix (Session 2)

LangChain `max_retries` + `timeout` already covers 80%.

---

# Lab — Session 1 (20 min)

1. Call `gpt-6-luna` via `ChatOpenAI`, print `.content`
2. Switch to `init_chat_model("google_genai:gemini-2.5-flash")` — what breaks?
3. Try the raw JSON: print `resp.json()` once, find `choices` + `usage`
4. Break it: set `max_tokens=10`, oversized input — observe errors

Stretch: route via `base_url` to a local proxy/mock.

---

# Takeaways

- LLMs are powerful stateless text functions — with cutoffs and hallucinations
- Cost = tokens x price. Latency = TTFT + tokens/throughput.
- Start raw to feel pain, ship with `ChatOpenAI` / `init_chat_model`
- Tune: sampling, reasoning effort, and other call parameters carefully
- Raw JSON has `choices` + `usage` — SDK/LangChain just parses it for you

---

# Streaming: Server-Sent Events (SSE)

LLM APIs stream tokens as they generate — not one big JSON blob.

SSE = one HTTP response kept open (`Content-Type: text/event-stream`).
Server pushes UTF-8 text events; the client reads them as they arrive.

- Browser: `EventSource` — auto-reconnect + `Last-Event-ID` resume
- LLM streaming: usually `fetch` / `requests` with `stream=True`
  (needs POST + auth; plain `EventSource` is GET-only)

---

# What streaming returns (response body)

Same POST as non-stream — but the **body** is not one JSON object.
`Content-Type: text/event-stream`. Exact wire shape:

```
data: {"id":"gen-...","object":"chat.completion.chunk","created":1796286455,
       "model":"openai/gpt-6-luna","choices":[{"index":0,
         "delta":{"content":"Hi","role":"assistant"},
         "finish_reason":null}]}

data: {"id":"gen-...","object":"chat.completion.chunk",...,
       "choices":[{"index":0,"delta":{"content":"!"},
         "finish_reason":null}]}

data: {"id":"gen-...","object":"chat.completion.chunk",...,
       "choices":[{"index":0,"delta":{"content":""},
         "finish_reason":"stop"}]}

data: {"id":"gen-...",...,"usage":{"prompt_tokens":9,
       "completion_tokens":6,"total_tokens":15}}

data: [DONE]
```

Each `data:` line = one chunk. Blank line separates events.
`delta.content` holds the next text piece. Final event may include `usage`.

---

# REST vs SSE vs WebSocket

| | REST | SSE | WebSocket |
| - | ---- | --- | --------- |
| Direction | request → one response | server → client only | both ways, anytime |
| Connection | open & close per call | one long HTTP response | HTTP Upgrade → socket |
| Data | any (JSON, binary, …) | UTF-8 text events | text **and** binary frames |
| Reconnect | N/A (new request) | built into `EventSource` | you build it |
| Fit | CRUD, one-shot answers | token streams, feeds | chat, games, co-edit |

Rule of thumb:
- Client mostly *listens*? → SSE (+ separate POSTs when needed)
- Both sides talk continuously? → WebSocket

Why LLM chat completions use SSE: one prompt in, many token deltas out.

---

# Sending image / audio over SSE

SSE is **text-only** — raw bytes in `data:` break framing / UTF-8.

Three options:

1. **Base64 in JSON** — small / time-critical chunks (~+33% size)
2. **URL reference** — stream a pointer; client fetches over normal HTTP
3. **Prefer WebSocket** — continuous high-rate audio/video (native binary)

```
event: audio
data: {"mime":"audio/pcm","b64":"AAAA...","done":false}

event: image
data: {"mime":"image/png","url":"/media/img_81.png"}
```

Decode base64 → append bytes in order → play / show.
Large media: send a URL, not megabytes inline on the stream.

---

# Images on REST — not stuck with base64

REST can carry real binary. Common ways to send media:

| Method | How |
| ------ | --- |
| **URL** | JSON points at `https://.../photo.png`; server fetches it |
| **Base64** | Image embedded in JSON as a data URI |
| **Multipart** | Raw file upload (`multipart/form-data`) |
| **Raw binary** | Body = image bytes + `Content-Type: image/png` |

OpenAI-style vision chat: usually JSON with a **URL** or **base64**
in `messages` — not raw bytes in the chat body.
Upload / image endpoints often take multipart or raw binary.

Direction for LLM calls:
- **Image in** → on the REST POST (before / instead of streaming)
- **Image out** (if streamed) → base64 or URL inside SSE events

---

# Next: Session 2

Current state: we can call any model reliably.
Problem: free-text prompts produce free-text chaos.

Next: prompts as code + structured outputs that downstream code can trust.

Read: LangChain messages + `with_structured_output`.

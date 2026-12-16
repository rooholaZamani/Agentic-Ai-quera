# راهنمای تمرین ۳: خطای بازیابی یا خطای مدل؟

هدف: پاسخ فقط از ادعاهای تأییدشده و شاهدهایی ساخته شود که واقعاً در بسته به مدل رسیده‌اند؛ سپس اولین محل خطا مشخص شود. صورت سؤال در کوئرا بررسی شده است. کد پکر در این راهنما کامل است؛ برای بقیه TODOها راهبرد و قرارداد آورده شده و پیاده‌سازی کامل هنوز لازم است.

## ۱. راه‌اندازی

```powershell
cd 'E:\Agentic AI\homework\week2\3'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v test.sample_test
```

چهار فایل دارای TODO: `packer.py`, `results.py`, `answer.py`, `grounding.py`. فایل‌های آماده شامل `booking.py`, `gateway.py`, `render.py`, `ranking.py`, `runner.py` و `policy.py` هستند. داده‌ها را ویرایش نکن. بدون کلید و شبکه می‌توان با ضبط‌های تیم تست کرد؛ دستورات لایو اختیاری‌اند.

## ۲. بسته شواهد

تابع `pack` در `week2_hw03/packer.py` را جایگزین کن:

```python
def pack(candidates: list[Candidate], max_excerpts: int = PACK_MAX_EXCERPTS,
         max_tokens: int = PACK_MAX_TOKENS) -> Packet:
    packet = Packet()
    seen_texts = set()
    for candidate in candidates:
        if len(packet.excerpts) >= max_excerpts:
            reason = "excerpt_limit"
        elif candidate.text in seen_texts:
            reason = "duplicate_text"
        elif packet.tokens + excerpt_tokens(candidate) > max_tokens:
            reason = "token_limit"
        else:
            tokens = excerpt_tokens(candidate)
            packet.excerpts.append(Excerpt(
                excerpt_id=candidate.chunk_id,
                section_ref=candidate.section_ref,
                header=excerpt_header(candidate),
                text=candidate.text,
                tokens=tokens,
            ))
            packet.tokens += tokens
            seen_texts.add(candidate.text)
            continue
        packet.dropped.append({"chunk_id": candidate.chunk_id, "reason": reason})
    return packet
```

ترتیب شرط‌ها مهم است؛ متن تکراری فقط با متن تکه‌های پذیرفته‌شده مقایسه می‌شود. کاندید بلند بریده نمی‌شود و کاندید کوتاه بعدی هنوز ممکن است جا شود.

```powershell
python -m unittest -v test.sample_test.SampleTest.test_step1_packer_skips_what_does_not_fit
```

## ۳. مدل‌های نتیجه و فراخوانی

در `results.py` مدل‌های Pydantic را طبق امضاهای موجود کامل کن؛ همه `extra="forbid"` دارند:

| مدل | قرارداد |
| --- | --- |
| `Claim` | `fact`, `value`, `excerpt_ids`؛ مقدار در `FACT_VOCABULARY` مجاز و فهرست ارجاعات غیرخالی |
| `ModelAnswer` | status از `answered` یا `insufficient_evidence`؛ حالت answered به متن و ادعای غیرخالی نیاز دارد |
| `Answered` | پاسخ نمایشی غیرخالی و ادعاهای غیرخالی؛ متن مدل فقط در `model_text` |
| `InsufficientEvidence` | دلیل از `INSUFFICIENT_REASONS` و متن اختیاری |
| `AnswerError` | kind از `ERROR_KINDS` و detail اختیاری |

در `answer.py`:

1. `build_messages`: فقط `SystemMessage(ANSWER_SYSTEM_PROMPT)` و `HumanMessage` قالب‌بندی‌شده با سؤال، تاریخ، scope، خروجی `booking_line()` و `packet.render()`؛ هیچ برچسب، شاهد بیرونی یا کاندید حذف‌شده وارد prompt نشود.
2. `parse_model_output`: یک لایه code fence اختیاری را بردار؛ JSON و ModelAnswer نامعتبر → `malformed_output`؛ اعلام کمبود شاهد → `InsufficientEvidence` با دلیل `model_reported_missing_support`؛ شناسه‌های خارج بسته → `citation_outside_packet` با شناسه‌های مرتب و جداشده با ویرگول؛ در غیر این صورت `ModelAnswer` برگردان.
3. `answer_question`: بسته خالی → بدون فراخوانی، `empty_packet`؛ در غیر این صورت دقیقاً یک `invoke` بدون retry. `BudgetExhausted` → `budget_exhausted` و `ProviderTimeout`/`ProviderError` → `provider_failure`، با نام کلاس در detail. usage اختیاری را نگه دار. پاسخ قابل پردازش را به `accept_answer` بده.

پیش از نوشتن، سازنده‌ها و انواع استثناها را در `gateway.py`, `booking.py`, `results.py` بخوان تا امضاها اشتباه نشوند.

## ۴. بررسی grounding و تشخیص خطا

در `grounding.py`:

- `citation_membership`: فقط ارجاع به شناسه‌های داخل packet؛ برای نتیجه غیر answered مقدار `None`.
- `claim_support`: برای هر ادعا، حداقل یک excerpt ارجاع‌شده باید در `section_facts` همان fact/value را داشته باشد و **جمله evidence عیناً در متن همان excerpt** باشد؛ بخش صحیح به‌تنهایی کافی نیست.
- `accept_answer`: هر ادعای بدون شاهد → `unsupported_claim` با `fact=value`های فاقد شاهد به ترتیب؛ در غیر این صورت پاسخ را با `render_answer` از ادعاهای معتبر بساز و متن مدل را صرفاً در `model_text` نگه دار.
- `answer_supported`: نتیجه Answered، پشتیبانی همه ادعاها و وجود همه ادعاهای ضروری کیس لازم است.
- `failure_stage`: به ترتیب `runtime_error` برای خطای provider/budget؛ `correct_abstention` برای کیس بی‌جواب با خودداری؛ `unsupported_generation` برای کیس بی‌جواب بدون خودداری؛ `none` برای جواب معتبر؛ `retrieval_miss` اگر شاهد در هیچ کاندیدی نیست؛ `context_selection_loss` اگر در کاندید بود ولی در بسته نیست؛ وگرنه `unsupported_generation`.

برای آشنایی با ساختار واقعی `case`, `index.evidence_span`, `index.contains` و قرارداد خروجی‌ها، تست‌های عمومی و `runner.py` را مطالعه کن. نمونه dx-13 نشان می‌دهد متن مدل قابل نمایش مستقیم نیست؛ dx-14 نشان می‌دهد ارجاع به چانک نادرست از بخش درست کافی نیست.

## ۵. آزمون و شواهد

```powershell
python -m week2_hw03 run
python -m week2_hw03 case rq-d03/retrieved
python -m unittest -v test.sample_test
python -m unittest discover tests -v
python -m week2_hw03 handoff
```

دست‌کم سه تست شخصی در `tests/test_mine.py` طبق صورت سؤال بنویس. `run` هشت کیس را در دو بازوی retrieved و reference و اجراهای تشخیصی را اجرا می‌کند؛ `evidence/pairs.csv` و `evidence/traces.jsonl` را بررسی کن. نتایج و حالت `staff_recording` را صادقانه در گزارش درج کن.

## ۶. اجرای لایو اختیاری و تحویل

شبیه‌ساز: `python -m week2_hw03 run --simulate --confirm`. بررسی بدون فراخوانی مدل: `python -m week2_hw03 preflight --live`. دستور `run --live` پیش‌نمایش است، اما افزودن `--confirm` سهمیه واقعی مصرف می‌کند. پیش از اجرای واقعی سقف هزینه و راهنمای کوئرا را بررسی کن. وضعیت شبیه‌ساز و لایو مجزاست؛ `.env` و `.week2_hw03/` خصوصی‌اند و تحویل نمی‌شوند. این راهنما اجرای لایو را لازم فرض نمی‌کند.

```powershell
python -m zipfile -c submission.zip week2_hw03 tests evidence report.md
python -m zipfile -l submission.zip
```

پوشه‌ها باید در ریشه ZIP باشند؛ محتوای دقیق و فایل‌های موردنیاز لایو را با صورت سؤال تطبیق بده.

"""Course settings for grounded answers. Provided: do not edit.

The judge uses its own copy of this file, so changing a number locally does not change what is graded.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVIDENCE = ROOT / "evidence"
PRIVATE = ROOT / ".week2_hw03"          # run ids, receipts and the result cache: never submitted

# retrieval (the completed retriever)
DEPTH, RRF_K = 12, 60
BM25_K1, BM25_B = 1.2, 0.75

# evidence packet
PACK_MAX_EXCERPTS, PACK_MAX_TOKENS = 4, 1600

# course gateway contract
COHORT_MODEL = "openai/gpt-5.4-nano"
MAX_INPUT_TOKENS, MAX_OUTPUT_TOKENS = 2800, 512
INPUT_USD_PER_MILLION, OUTPUT_USD_PER_MILLION = 0.20, 1.25
RESERVE_USD_PER_ATTEMPT = 0.00120       # the worst case at both caps: 2800 x $0.20/M + 512 x $1.25/M
PRACTICE_ATTEMPTS, PROTECTED_ATTEMPTS = 30, 20
COHORT_CEILING_USD = 5.00               # the simulator's cohort ledger; the course team sets the gateway's own ceiling

ARMS = ("retrieved", "reference")
MODES = ("live", "staff_recording", "replay")

FACT_VOCABULARY: dict[str, list[str]] = json.loads((DATA / "fact_vocabulary.json").read_text(encoding="utf-8"))

ANSWER_SYSTEM_PROMPT = (
    "تو دستیار آیین‌نامه‌های رزرو «پردیس کندو» هستی. فقط از تکه‌های شاهدی که در پیام کاربر آمده استفاده کن. "
    "اگر این تکه‌ها برای جواب کافی نیستند، حدس نزن و وضعیت insufficient_evidence بده.\n"
    "خروجی فقط یک آبجکت JSON است با کلیدهای status و answer و claims. status یکی از answered و "
    "insufficient_evidence است. answer یک جواب کوتاه فارسی است. claims لیستی از ادعاهاست و هر ادعا کلیدهای "
    "fact و value و excerpt_ids دارد. excerpt_ids آیدی تکه‌هایی است که ادعا را نشان می‌دهند، دقیقاً همان‌طور که "
    "در کروشهٔ اول هر تکه آمده است. fact و value فقط از این لیست انتخاب می‌شوند:\n"
    + "\n".join(f"{fact}: {', '.join(values)}" for fact, values in sorted(FACT_VOCABULARY.items()))
)

HUMAN_TEMPLATE = (
    "پرسش: {question}\n"
    "تاریخ: {as_of}\n"
    "دامنه: {scope}\n"
    "رزرو: {booking}\n"
    "\n"
    "تکه‌های شاهد:\n"
    "{evidence}"
)


@dataclass(frozen=True)
class GatewaySettings:
    base_url: str
    api_key: str
    model: str


def read_env() -> dict:
    env = dict(os.environ)
    dotenv = ROOT / ".env"
    if dotenv.exists():
        for line in dotenv.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() and not key.strip().startswith("#"):
                env.setdefault(key.strip(), value.strip())
    return env


def gateway_settings() -> GatewaySettings:
    """Live gateway settings from the environment or .env. The course team announces the values separately."""
    env = read_env()
    missing = [k for k in ("COURSE_API_BASE_URL", "COURSE_API_KEY", "COURSE_MODEL") if not env.get(k)]
    if missing:
        raise RuntimeError(f"live mode needs {', '.join(missing)} (see .env.example)")
    return GatewaySettings(env["COURSE_API_BASE_URL"].rstrip("/"), env["COURSE_API_KEY"], env["COURSE_MODEL"])

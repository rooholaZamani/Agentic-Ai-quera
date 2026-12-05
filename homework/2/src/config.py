"""Course settings for the tool-contracts exercise. Provided: do not edit."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVIDENCE = ROOT / "evidence"

COHORT_MODEL = "openai/gpt-5.4-nano"
MAX_INPUT_TOKENS = 2400
MAX_OUTPUT_TOKENS = 512
MAX_RESULT_TOKENS = 120

TOOL_NAMES = ("get_booking", "get_room_rules")
ERROR_CODES = ("INVALID_ARGUMENTS", "UNKNOWN_TOOL", "NOT_FOUND", "INVALID_RESULT", "TEMPORARY_FAILURE")
CATALOG_VARIANTS = ("ambiguous", "precise")
MODES = ("replay", "live", "staff_recording", "skipped")


def gateway_env() -> dict[str, str]:
    """COURSE_API_BASE_URL, COURSE_API_KEY and COURSE_MODEL from the environment or a local .env file."""
    env = dict(os.environ)
    dotenv = ROOT / ".env"
    if dotenv.exists():
        for line in dotenv.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() and not key.strip().startswith("#"):
                env.setdefault(key.strip(), value.strip())
    missing = [k for k in ("COURSE_API_BASE_URL", "COURSE_API_KEY", "COURSE_MODEL") if not env.get(k)]
    if missing:
        raise RuntimeError(f"live mode needs these settings: {', '.join(missing)} (see .env.example)")
    return {k: env[k] for k in ("COURSE_API_BASE_URL", "COURSE_API_KEY", "COURSE_MODEL")}

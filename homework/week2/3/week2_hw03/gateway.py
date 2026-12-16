"""Model clients and a replayable simulator of the course gateway. Provided: do not edit.

Clients (LangChain chat models; each one keeps the requests it received in `.requests`):

    ReplayChatModel(recording)          one recorded answer, or a recorded failure ("timeout", "provider", "budget")
    GatewayChatModel(transport, ...)    one generation through the gateway (live or simulated), no SDK retries

Failures a client can raise, so the answer step can keep them apart:

    ProviderTimeout     the request may have reached the provider; the outcome is unknown
    ProviderError       the provider or the gateway failed or refused the request
    BudgetExhausted     no allowance is left in this pool (or in the cohort budget)

GatewaySimulator is a local stand-in for the course gateway with the same bookkeeping as the deployed
service (the course team tests the deployed gateway against the same contract):

    - two pools per student, practice and protected (official items only), and a cohort ceiling in USD
    - the gateway counts the input tokens itself and refuses a request over the input cap before any charge
    - an atomic reservation (one attempt and the worst-case cost) before dispatch, one request in flight
    - the same idempotency key and payload returns the stored receipt; a reused key with another payload is refused
    - billed usage never goes over the caps, and an unknown outcome stays held until it is reconciled
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Callable

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field

from .config import (COHORT_CEILING_USD, INPUT_USD_PER_MILLION, MAX_INPUT_TOKENS, MAX_OUTPUT_TOKENS,
                     OUTPUT_USD_PER_MILLION, PRACTICE_ATTEMPTS, PROTECTED_ATTEMPTS, RESERVE_USD_PER_ATTEMPT)
from .tokens import estimate_tokens, message_tokens

LOCK_STALE_SECONDS = 120        # longer than the 60 s request timeout: an older lock belongs to a stopped process


class ProviderTimeout(Exception):
    """The request may have been dispatched; the outcome is unknown until reconciled."""


class ProviderError(Exception):
    """The provider or the gateway failed or refused the request."""


class BudgetExhausted(Exception):
    """No allowance left in the requested pool or in the cohort budget."""


def as_dicts(messages) -> list[dict]:
    """Messages as {"role", "content"} dicts (LangChain messages or dicts that already have this shape)."""
    out = []
    for m in messages:
        if isinstance(m, dict):
            out.append({"role": m["role"], "content": m["content"]})
        else:
            out.append({"role": m.type, "content": m.content if isinstance(m.content, str) else json.dumps(m.content)})
    return out


def digest_of(dicts: list[dict]) -> str:
    canon = json.dumps(dicts, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def request_digest(messages) -> str:
    """Canonical digest of a request: roles and contents, nothing else."""
    return digest_of(as_dicts(messages))


def estimated_input_tokens(messages) -> int:
    """The course estimate (see tokens.py). The gateway enforces the cap on its own count, not on this one."""
    return message_tokens(as_dicts(messages))


def charge_usd(usage: dict | None) -> float:
    if not usage:
        return 0.0
    return round(usage.get("input_tokens", 0) * INPUT_USD_PER_MILLION / 1e6
                 + usage.get("output_tokens", 0) * OUTPUT_USD_PER_MILLION / 1e6, 8)


def _result(content: str, usage: dict | None, metadata: dict | None = None) -> ChatResult:
    msg = AIMessage(content=content, response_metadata=metadata or {})
    if usage:
        msg.usage_metadata = {"input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
                              "total_tokens": usage["input_tokens"] + usage["output_tokens"]}
    return ChatResult(generations=[ChatGeneration(message=msg)])


class ReplayChatModel(BaseChatModel):
    """Replays one recorded answer. `recording` is {"content", "usage"?} or {"error": "timeout"|"provider"|"budget"}."""

    recording: dict
    requests: list = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "course-replay"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        self.requests.append(as_dicts(messages))
        error = self.recording.get("error")
        if error == "timeout":
            raise ProviderTimeout("recorded timeout")
        if error == "budget":
            raise BudgetExhausted("recorded budget exhaustion")
        if error:
            raise ProviderError(f"recorded provider failure: {error}")
        return _result(self.recording["content"], self.recording.get("usage"))


class GatewayChatModel(BaseChatModel):
    """One generation through a gateway transport: transport(messages, meta) -> {"content", "usage", "receipt_id"}."""

    transport: Any
    meta: dict
    requests: list = Field(default_factory=list)
    outputs: list = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "course-gateway"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        self.requests.append(as_dicts(messages))
        out = self.transport(messages, self.meta)
        self.outputs.append(out)
        return _result(out["content"], out.get("usage"), {"receipt_id": out.get("receipt_id")})


def course_headers(meta: dict) -> dict:
    """The headers the gateway reads: the idempotency key, the run, the item and the pool."""
    return {"Idempotency-Key": meta["idempotency_key"], "X-Course-Run": meta["run_id"],
            "X-Course-Case": meta["case_id"], "X-Course-Arm": meta["arm"], "X-Course-Pool": meta["pool"]}


class OpenAITransport:
    """The real course gateway, through langchain-openai with SDK retries disabled.

    The gateway returns the receipt id as the completion id. A timeout, a 502 or a 504 means the request
    may have reached the provider: the outcome is unknown and the item is held, never resent on its own.
    """

    UNKNOWN_STATUSES = (502, 504)

    def __init__(self, settings):
        self.settings = settings
        self.last_outcome: str | None = None
        self.last_receipt: dict | None = None

    def __call__(self, messages, meta: dict) -> dict:
        self.last_outcome = "never_dispatched"
        self.last_receipt = None
        try:
            import openai
            from langchain_openai import ChatOpenAI  # imported lazily: replay never needs it
        except ImportError as exc:
            raise ProviderError(f"{exc} (pip install -r requirements-live.txt)") from exc
        model = ChatOpenAI(base_url=self.settings.base_url, api_key=self.settings.api_key, model=self.settings.model,
                           max_retries=0, timeout=60, max_tokens=MAX_OUTPUT_TOKENS, default_headers=course_headers(meta))
        try:
            msg = model.invoke(messages)
        except openai.APITimeoutError as exc:
            self.last_outcome = "unknown"
            raise ProviderTimeout(str(exc)) from exc
        except openai.APIStatusError as exc:
            if exc.status_code in self.UNKNOWN_STATUSES:
                self.last_outcome = "unknown"
                raise ProviderTimeout(f"gateway status {exc.status_code}: outcome unknown") from exc
            self.last_outcome = "rejected"
            if exc.status_code in (402, 429) and "budget" in str(exc).lower():
                raise BudgetExhausted(str(exc)) from exc
            raise ProviderError(f"gateway status {exc.status_code}") from exc
        except openai.APIError as exc:
            self.last_outcome = "unknown"
            raise ProviderError(str(exc)) from exc
        self.last_outcome = "completed"
        usage = msg.usage_metadata or {}
        metadata = msg.response_metadata or {}
        receipt_id = metadata.get("receipt_id") or metadata.get("id")
        self.last_receipt = {"receipt_id": receipt_id}
        return {"content": msg.content, "receipt_id": receipt_id,
                "usage": {"input_tokens": usage.get("input_tokens", 0), "output_tokens": usage.get("output_tokens", 0)}}


# --------------------------------------------------------------------------- simulator

def idempotency_key(run_id: str, case_id: str, arm: str, digest: str) -> str:
    """Per-student key (the gateway adds the student's identity): run, case, arm and request digest."""
    return hashlib.sha256(f"{run_id}|{case_id}|{arm}|{digest}".encode("utf-8")).hexdigest()


class GatewayBusy(Exception):
    """Another request of this student is in flight (the lock is held)."""


class GatewaySimulator:
    """A local, persistent stand-in for the course gateway. `upstream(case_id, arm)` gives the provider answer.

    State is written atomically and guarded by a lock file, so two terminals cannot reserve the same
    allowance, and a request left in flight by a stopped process becomes an unknown, held outcome.
    """

    def __init__(self, state_path: Path, upstream: Callable[[str, str], dict], official: set[tuple[str, str]],
                 faults: dict[str, str] | None = None, cohort_limit_usd: float = COHORT_CEILING_USD):
        self.path = Path(state_path)
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self.upstream = upstream
        self.official = official
        self.faults = faults or {}
        self.cohort_limit_usd = cohort_limit_usd
        self.state = self._load()

    # -- persistence
    def _fresh(self) -> dict:
        return {"pools": {"practice": {"limit": PRACTICE_ATTEMPTS, "used": 0, "held": 0},
                          "protected": {"limit": PROTECTED_ATTEMPTS, "used": 0, "held": 0}},
                "cohort": {"limit_usd": self.cohort_limit_usd, "spent_usd": 0.0, "reserved_usd": 0.0},
                "receipts": {}, "in_flight": None, "next": 1}

    def _load(self) -> dict:
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return self._fresh()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        os.replace(tmp, self.path)                                  # a crash never leaves half a file

    @contextlib.contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(2):
            try:
                fd = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                try:
                    stale = time.time() - self.lock_path.stat().st_mtime > LOCK_STALE_SECONDS
                except FileNotFoundError:
                    stale = True
                if not stale:
                    raise GatewayBusy("another request is in flight") from None
                self.lock_path.unlink(missing_ok=True)
        else:
            raise GatewayBusy("another request is in flight")
        try:
            os.write(fd, str(os.getpid()).encode("ascii"))
            os.close(fd)
            self.state = self._load()                               # another terminal may have changed it
            self._recover()
            yield
        finally:
            self.lock_path.unlink(missing_ok=True)

    def _recover(self) -> None:
        """Holding the lock, nothing else can be mid-dispatch: a request still marked in flight was cut off."""
        key = self.state.get("in_flight")
        if key is None:
            return
        receipt = self.state["receipts"].get(key)
        if receipt is not None and receipt["state"] == "pending":
            receipt["state"] = "unknown"                             # it may have reached the provider: keep it held
        self.state["in_flight"] = None
        self.save()

    # -- reading
    def balances(self) -> dict:
        return {name: {"left": p["limit"] - p["used"] - p["held"], "used": p["used"], "held": p["held"]}
                for name, p in self.state["pools"].items()}

    def cohort(self) -> dict:
        c = self.state["cohort"]
        left = round(c["limit_usd"] - c["spent_usd"] - c["reserved_usd"], 8)
        return {"limit_usd": c["limit_usd"], "spent_usd": c["spent_usd"], "reserved_usd": c["reserved_usd"], "left_usd": left}

    def receipt(self, receipt_id: str) -> dict:
        for receipt in self._load()["receipts"].values():
            if receipt["receipt_id"] == receipt_id:
                return dict(receipt)
        raise KeyError(f"no receipt {receipt_id}")

    def _new_receipt(self, **fields) -> dict:
        rid = f"rcpt-{self.state['next']:04d}"
        self.state["next"] += 1
        return dict(fields, receipt_id=rid)

    # -- one request
    def submit(self, *, pool: str, key: str, run_id: str, case_id: str, arm: str, messages) -> dict:
        """Admit, reserve, dispatch and record one request. Returns a receipt (a dict)."""
        base = {"pool": pool, "run_id": run_id, "case_id": case_id, "arm": arm}
        try:
            with self._locked():
                return self._submit(base, key, as_dicts(messages))
        except GatewayBusy:
            return dict(base, state="rejected", reason="rate_limited_one_in_flight", charged_usd=0.0)

    def _submit(self, base: dict, key: str, dicts: list[dict]) -> dict:
        pool, case_id, arm = base["pool"], base["case_id"], base["arm"]
        digest = digest_of(dicts)
        input_tokens = message_tokens(dicts)                         # the gateway's own count
        if pool not in self.state["pools"]:
            return dict(base, state="rejected", reason="unknown_pool", charged_usd=0.0)
        if input_tokens > MAX_INPUT_TOKENS:
            return dict(base, state="rejected", reason="oversized_request", input_tokens=input_tokens, charged_usd=0.0)
        if pool == "protected" and (case_id, arm) not in self.official:
            return dict(base, state="rejected", reason="not_an_official_case_or_arm", charged_usd=0.0)
        old = self.state["receipts"].get(key)
        if old is not None and old["digest"] != digest:
            return dict(base, state="rejected", reason="key_reused_with_different_payload", charged_usd=0.0)
        if old is not None and old["state"] in ("pending", "completed", "unknown"):
            return dict(old, duplicate=True)                       # nothing new is dispatched or charged
        if old is not None:                                        # settled without a result: a deliberate retry
            del self.state["receipts"][key]
        p, cohort = self.state["pools"][pool], self.state["cohort"]
        if p["used"] + p["held"] >= p["limit"]:
            return dict(base, state="rejected", reason="budget_exhausted", charged_usd=0.0)
        if cohort["spent_usd"] + cohort["reserved_usd"] + RESERVE_USD_PER_ATTEMPT > cohort["limit_usd"] + 1e-12:
            return dict(base, state="rejected", reason="cohort_budget_exhausted", charged_usd=0.0)
        p["held"] += 1                                             # atomic reservation before dispatch
        cohort["reserved_usd"] = round(cohort["reserved_usd"] + RESERVE_USD_PER_ATTEMPT, 8)
        receipt = self._new_receipt(**base, digest=digest, state="pending", charged_usd=0.0, usage=None, content=None,
                                    input_tokens=input_tokens, reserved_usd=RESERVE_USD_PER_ATTEMPT)
        self.state["receipts"][key] = receipt
        self.state["in_flight"] = key
        self.save()
        fault = self.faults.get(f"{case_id}/{arm}")
        if fault == "refused":                                     # confirmed: never reached the provider
            self._release(p, cohort)
            receipt.update(state="never_dispatched")
        elif fault == "timeout":                                   # dispatched, outcome unknown: keep it held
            receipt.update(state="unknown")
        else:
            answer = self.upstream(case_id, arm)
            usage = answer.get("usage") or {}
            billed = {"input_tokens": min(usage.get("input_tokens", 0), MAX_INPUT_TOKENS),
                      "output_tokens": min(usage.get("output_tokens", 0), MAX_OUTPUT_TOKENS)} if usage else {}
            cost = min(charge_usd(billed), RESERVE_USD_PER_ATTEMPT)
            self._release(p, cohort)
            if cost > 0.0:
                p["used"] += 1
                cohort["spent_usd"] = round(cohort["spent_usd"] + cost, 8)
            receipt.update(state="completed", content=answer["content"], usage=billed or None, charged_usd=cost)
        self.state["in_flight"] = None
        self.save()
        return dict(receipt)

    @staticmethod
    def _release(pool: dict, cohort: dict) -> None:
        pool["held"] -= 1
        cohort["reserved_usd"] = round(cohort["reserved_usd"] - RESERVE_USD_PER_ATTEMPT, 8)

    def reconcile(self, receipt_id: str, billed: bool) -> dict:
        """Settle an unknown outcome: billed uses the allowance (at the reserved cost), not billed releases it."""
        with self._locked():
            for receipt in self.state["receipts"].values():
                if receipt["receipt_id"] == receipt_id and receipt["state"] == "unknown":
                    p, cohort = self.state["pools"][receipt["pool"]], self.state["cohort"]
                    self._release(p, cohort)
                    if billed:
                        p["used"] += 1
                        cohort["spent_usd"] = round(cohort["spent_usd"] + RESERVE_USD_PER_ATTEMPT, 8)
                        receipt.update(state="billed_without_result", charged_usd=RESERVE_USD_PER_ATTEMPT)
                    else:
                        receipt.update(state="released")
                    self.save()
                    return dict(receipt)
        raise KeyError(f"no unknown receipt {receipt_id}")


class SimulatorTransport:
    """GatewayChatModel transport that goes through a GatewaySimulator."""

    def __init__(self, simulator: GatewaySimulator):
        self.simulator = simulator
        self.last_receipt: dict | None = None
        self.last_outcome: str | None = None

    def __call__(self, messages, meta: dict) -> dict:
        receipt = self.simulator.submit(pool=meta["pool"], key=meta["idempotency_key"], run_id=meta["run_id"],
                                        case_id=meta["case_id"], arm=meta["arm"], messages=messages)
        self.last_receipt = receipt
        state = receipt["state"]
        self.last_outcome = state
        if state == "completed":
            return {"content": receipt["content"], "usage": receipt["usage"], "receipt_id": receipt["receipt_id"]}
        if state in ("unknown", "pending"):
            raise ProviderTimeout(f"{receipt['receipt_id']}: outcome {state}")
        if state == "rejected" and receipt["reason"] in ("budget_exhausted", "cohort_budget_exhausted"):
            raise BudgetExhausted(receipt["reason"])
        raise ProviderError(f"{state}: {receipt.get('reason', receipt.get('receipt_id'))}")


__all__ = ["BudgetExhausted", "GatewayBusy", "GatewayChatModel", "GatewaySimulator", "OpenAITransport", "ProviderError",
           "ProviderTimeout", "ReplayChatModel", "SimulatorTransport", "as_dicts", "charge_usd", "course_headers",
           "digest_of", "estimate_tokens", "estimated_input_tokens", "idempotency_key", "request_digest"]

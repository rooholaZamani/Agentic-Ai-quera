"""The paired evaluation, the diagnostic runs, the evidence files and the live/simulated gateway runs.
Provided: do not edit.

Items:
    pairs        8 answerable cases x 2 arms ("retrieved": the retriever's candidates, "reference": the
                 staff reference evidence), answered by a live run or by labelled staff recordings
    diagnostics  offline runs with scripted model outputs (abstention, misses, malformed output, ...)

Gateway runs keep their state in .week2_hw03/, one folder per mode: live/ for the course gateway and
simulate/ for the local simulator, so a rehearsal never counts as a live run. An official item counts as
done only when its stored answer came from the same request (digest) with the same model settings.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path

from .booking import load_bookings, scoped_question
from .config import (ARMS, COHORT_MODEL, DATA, EVIDENCE, MAX_INPUT_TOKENS, MAX_OUTPUT_TOKENS, PACK_MAX_TOKENS,
                     PRIVATE, RESERVE_USD_PER_ATTEMPT, read_env)
from .gateway import (GatewayChatModel, GatewaySimulator, OpenAITransport, ReplayChatModel, SimulatorTransport,
                      estimated_input_tokens, idempotency_key, request_digest)
from .index import Index
from .ranking import retrieve

PAIR_COLUMNS = ["case_id", "arm", "mode", "reference_sections", "packed_sections", "reference_coverage",
                "answer_status", "citations_in_packet", "claim_support", "answer_supported", "improved_in_reference",
                "failure_stage", "input_tokens", "output_tokens"]
LIVE_ANSWERS = EVIDENCE / "live_answers.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class Data:
    """Everything the runs read from data/ (the judge builds one from its own copy)."""

    def __init__(self, root: Path = DATA):
        self.root = Path(root)
        self.cases = {c["case_id"]: c for c in read_jsonl(self.root / "cases.jsonl")}
        pairs = json.loads((self.root / "pairs.json").read_text(encoding="utf-8"))
        self.pairs: list[str] = pairs["pairs"]
        self.reference_packs: dict[str, list[str]] = pairs["reference_packs"]
        self.diagnostics = read_jsonl(self.root / "diagnostics.jsonl")
        self.recordings = {(r["case_id"], r["arm"]): r for r in read_jsonl(self.root / "recordings" / "staff.jsonl")}
        self.section_facts = json.loads((self.root / "section_facts.json").read_text(encoding="utf-8"))
        self.bookings = load_bookings(self.root / "bookings.json")

    def pair_items(self) -> list[dict]:
        return [{"item_id": f"{cid}/{arm}", "case_id": cid, "arm": arm, "budget": PACK_MAX_TOKENS}
                for cid in self.pairs for arm in ARMS]

    def candidates(self, index: Index, item: dict) -> list[str]:
        case = self.cases[item["case_id"]]
        if "candidates" in item:                    # a diagnostic with hand-picked candidates
            return list(item["candidates"])
        if item["arm"] == "reference":
            return list(self.reference_packs[item["case_id"]])
        scoped = scoped_question(dict(case, as_of=item.get("as_of", case["as_of"])), self.bookings)
        return retrieve(index, scoped.question, scoped.as_of, scoped.scope)["candidates"]


def live_answers(path: Path = LIVE_ANSWERS) -> dict[tuple[str, str], dict]:
    return {(r["case_id"], r["arm"]): r for r in read_jsonl(path)} if path.exists() else {}


def _scoped(data: Data, item: dict):
    case = data.cases[item["case_id"]]
    return scoped_question(dict(case, as_of=item.get("as_of", case["as_of"])), data.bookings)


def _packet(data: Data, index: Index, item: dict, candidates: list[str]):
    from .packer import candidates_from_index, pack

    return pack(candidates_from_index(index, candidates), max_tokens=item.get("budget", PACK_MAX_TOKENS))


def validator_of(result) -> str:
    if result.status == "answered":
        return "accepted"
    if result.status == "insufficient_evidence":
        return f"insufficient:{result.reason}"
    return f"rejected:{result.kind}"


def run_item(data: Data, index: Index, item: dict, client, mode: str) -> dict:
    """One item through retrieval, packing, the answer step and the checks, as a trace record."""
    from .answer import answer_question
    from .grounding import citation_membership, claim_support, failure_stage

    case = data.cases[item["case_id"]]
    scoped = _scoped(data, item)
    candidates = data.candidates(index, item)
    packet = _packet(data, index, item, candidates)
    run = answer_question(client, scoped, packet, data.section_facts)
    result = run.result
    validator = validator_of(result)
    return {
        "item_id": item["item_id"], "case_id": case["case_id"], "arm": item["arm"], "mode": mode,
        "question": scoped.question, "as_of": scoped.as_of, "scope": scoped.scope,
        "booking_id": scoped.booking.booking_id if scoped.booking else None,
        "candidates": candidates, "packed": packet.ids(), "packed_sections": [e.section_ref for e in packet.excerpts],
        "packet_tokens": packet.tokens, "dropped": packet.dropped, "model_called": run.called,
        "requests": len(getattr(client, "requests", [])), "validator": validator,
        "citations_in_packet": citation_membership(result, packet),
        "claim_support": claim_support(result, packet, data.section_facts),
        "status": result.status, "result": result.model_dump(),
        "failure_stage": failure_stage(case, candidates, packet, result, index, data.section_facts),
        "usage": run.usage,
    }


def pair_rows(data: Data, index: Index, traces: list[dict]) -> list[dict]:
    from .grounding import answer_supported
    from .packer import Packet, Excerpt
    from .results import Answered

    by_item = {t["item_id"]: t for t in traces}
    rows = []
    for cid in data.pairs:
        case = data.cases[cid]
        supported = {}
        for arm in ARMS:
            t = by_item[f"{cid}/{arm}"]
            packet = Packet([Excerpt(i, s, "", index.texts[i], 0) for i, s in zip(t["packed"], t["packed_sections"])])
            result = Answered.model_validate(t["result"]) if t["status"] == "answered" else None
            supported[arm] = answer_supported(result, packet, data.section_facts, case["claims"]) if result else False
        for arm in ARMS:
            t = by_item[f"{cid}/{arm}"]
            spans = [index.evidence_span(r["section"], r["evidence"]) for r in case["required"]]
            covered = sum(1 for span in spans if any(index.contains(i, span) for i in t["packed"]))
            status = t["status"] if t["status"] != "error" else f"error:{t['result']['kind']}"
            cite = {True: "yes", False: "no", None: ""}[t["citations_in_packet"]]
            support = f"{sum(t['claim_support'])}/{len(t['claim_support'])}" if t["status"] == "answered" else ""
            improved = ("yes" if supported["reference"] and not supported["retrieved"] else "no") if arm == "reference" else ""
            usage = t["usage"] or {}
            rows.append({
                "case_id": cid, "arm": arm, "mode": t["mode"],
                "reference_sections": "|".join(r["section"] for r in case["required"]),
                "packed_sections": "|".join(t["packed_sections"]), "reference_coverage": f"{covered}/{len(spans)}",
                "answer_status": status, "citations_in_packet": cite, "claim_support": support,
                "answer_supported": "yes" if supported[arm] else "no", "improved_in_reference": improved,
                "failure_stage": t["failure_stage"], "input_tokens": str(usage.get("input_tokens", "")),
                "output_tokens": str(usage.get("output_tokens", "")),
            })
    return rows


def run_all(data: Data | None = None, index: Index | None = None, live: dict | None = None) -> tuple[list[dict], list[dict]]:
    """Offline run of every pair and diagnostic. Live answers (if any) replace the staff recordings."""
    data = data or Data()
    index = index or Index(data=data.root)
    live = live_answers() if live is None else live
    traces = []
    for item in data.pair_items():
        key = (item["case_id"], item["arm"])
        if key in live:
            client, mode = ReplayChatModel(recording={"content": live[key]["content"], "usage": live[key].get("usage")}), "live"
        else:
            client, mode = ReplayChatModel(recording=data.recordings[key]), "staff_recording"
        traces.append(run_item(data, index, item, client, mode))
    for item in data.diagnostics:
        traces.append(run_item(data, index, item, ReplayChatModel(recording=item["output"]), "replay"))
    return traces, pair_rows(data, index, traces)


def write_evidence(traces: list[dict], rows: list[dict]) -> None:
    EVIDENCE.mkdir(exist_ok=True)
    with (EVIDENCE / "traces.jsonl").open("w", encoding="utf-8") as handle:
        for t in traces:
            handle.write(json.dumps(t, ensure_ascii=False, sort_keys=True) + "\n")
    with (EVIDENCE / "pairs.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PAIR_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# --------------------------------------------------------------------------- live and simulated runs

RUN_MODES = ("live", "simulate")


def mode_dir(mode: str) -> Path:
    return PRIVATE / mode


def run_state_path(mode: str) -> Path:
    return mode_dir(mode) / "run.json"


def practice_log(mode: str) -> Path:
    return mode_dir(mode) / "practice.jsonl"


SIMULATOR_STATE = mode_dir("simulate") / "gateway.json"
LEGACY_STATE = PRIVATE / "run.json"            # the single shared file of an older version: never read


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    (PRIVATE / ".gitignore").write_text("*\n", encoding="utf-8")
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)                       # a crash never leaves half a file


def model_name(mode: str) -> str:
    """The model a run in this mode talks to. It is part of what makes a stored answer current."""
    if mode == "live":
        return read_env().get("COURSE_MODEL") or COHORT_MODEL
    return f"simulator:{COHORT_MODEL}"


def config_version(mode: str) -> str:
    canon = json.dumps({"mode": mode, "model": model_name(mode), "max_output_tokens": MAX_OUTPUT_TOKENS},
                       sort_keys=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()[:16]


def load_run(mode: str, new_run: bool = False) -> dict:
    """The persisted run of this mode (resume) or, with new_run or on the first run, a fresh run id."""
    if mode not in RUN_MODES:
        raise ValueError(f"unknown mode {mode}")
    path = run_state_path(mode)
    if path.exists() and not new_run:
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("mode") == mode:
            return state
    return {"mode": mode, "run_id": f"run-{secrets.token_hex(5)}", "items": {}}


def save_run(state: dict) -> None:
    _write_json(run_state_path(state["mode"]), state)


def item_status(entry: dict | None, digest: str, config: str) -> str:
    """done: answered for this exact request and config. changed: answered, but for another request or
    config. held: outcome unknown. pending: anything else (never sent, refused, released)."""
    if not entry:
        return "pending"
    if entry.get("state") == "completed":
        return "done" if (entry.get("digest"), entry.get("config")) == (digest, config) else "changed"
    if entry.get("state") == "unknown":
        return "held"
    return "pending"


def simulator(data: Data, faults: dict | None = None) -> GatewaySimulator:
    official = {(cid, arm) for cid in data.pairs for arm in ARMS}

    def upstream(case_id: str, arm: str) -> dict:
        return data.recordings[(case_id, arm)]

    return GatewaySimulator(SIMULATOR_STATE, upstream, official, faults)


def pools_line(balances: dict) -> str:
    return ", ".join(f"{name} {b['left']} left ({b['used']} used, {b['held']} held)" for name, b in balances.items())


def plan_live(data: Data, index: Index) -> list[dict]:
    from .answer import build_messages

    plan = []
    for item in data.pair_items():
        candidates = data.candidates(index, item)
        packet = _packet(data, index, item, candidates)
        messages = build_messages(_scoped(data, item), packet)
        plan.append(dict(item, candidates=candidates, packet=packet, messages=messages,
                         input_tokens=estimated_input_tokens(messages), digest=request_digest(messages)))
    return plan


def _transport(simulate: bool, sim: GatewaySimulator | None):
    from .config import gateway_settings

    return SimulatorTransport(sim) if simulate else OpenAITransport(gateway_settings())


def _send(transport, data: Data, p: dict, meta: dict) -> tuple[str, str | None, object, dict, int]:
    """One gateway attempt for a planned item: (outcome, receipt id, AnswerRun, transport output, requests)."""
    from .answer import answer_question

    client = GatewayChatModel(transport=transport, meta=meta)
    run = answer_question(client, _scoped(data, p), p["packet"], data.section_facts)
    outcome = transport.last_outcome or "never_dispatched"
    output = client.outputs[-1] if client.outputs else {}
    receipt = output.get("receipt_id") or (getattr(transport, "last_receipt", None) or {}).get("receipt_id")
    return outcome, receipt, run, output, len(client.requests)


def live_run(*, simulate: bool, confirm: bool, new_run: bool, retry_unknown: bool, faults: dict | None = None,
             data: Data | None = None) -> int:
    """Preview, then (with confirm) run the 16 official items once each through the protected pool."""
    mode = "simulate" if simulate else "live"
    data = data or Data()
    index = Index(data=data.root)
    state = load_run(mode, new_run)
    config = config_version(mode)
    plan = plan_live(data, index)
    status = {p["item_id"]: item_status(state["items"].get(p["item_id"]), p["digest"], config) for p in plan}
    done = [i for i, st in status.items() if st == "done"]
    changed = [i for i, st in status.items() if st == "changed"]
    held = [i for i, st in status.items() if st == "held"]
    pending = [p for p in plan if status[p["item_id"]] in ("pending", "changed")
               or (retry_unknown and status[p["item_id"]] == "held")]
    print(f"{'simulated' if simulate else 'live'} run {state['run_id']}: {len(plan)} official items, "
          f"{len(done)} already completed, {len(pending)} to send")
    if LEGACY_STATE.exists():
        print(f"note: {LEGACY_STATE.relative_to(PRIVATE.parent)} comes from an older version and is ignored")
    if changed:
        print(f"changed since they were answered (prompt, packet or model), sent again: {', '.join(changed)}")
    for p in pending:
        print(f"  {p['item_id']:<22} ~{p['input_tokens']} input tokens (course estimate)")
    print(f"at most {len(pending)} attempt{'' if len(pending) == 1 else 's'} from the {'simulator protected' if simulate else 'shared'} pool, "
          f"at most ${len(pending) * (RESERVE_USD_PER_ATTEMPT if simulate else 0.00062):.5f} reserved")
    if held and not retry_unknown:
        where = "gateway reconcile" if simulate else "the course team"
        print(f"held (outcome unknown, not resent): {', '.join(held)}. Settle it with {where}, then add --retry-unknown.")
    sim = simulator(data, faults) if simulate else None
    if sim:
        print(f"pools: {pools_line(sim.balances())}")
    if not confirm:
        print("nothing sent. Add --confirm to spend these attempts.")
        return 0
    transport = _transport(simulate, sim)
    for p in pending:
        key = idempotency_key(state["run_id"], p["case_id"], p["arm"], f"{p['digest']}|{config}")
        meta = {"run_id": state["run_id"], "case_id": p["case_id"], "arm": p["arm"], "pool": "protected",
                "idempotency_key": key}
        outcome, receipt, run, output, requests = _send(transport, data, p, meta)
        entry = {"state": outcome, "digest": p["digest"], "config": config, "receipt_id": receipt, "requests": requests}
        if outcome == "completed":
            entry.update(content=output.get("content"), usage=run.usage)
        state["items"][p["item_id"]] = entry
        save_run(state)
        print(f"  {p['item_id']:<22} {outcome:<17} receipt={receipt} result={validator_of(run.result)}")
        if outcome != "completed":
            print("stopped: nothing else was sent. Check this receipt, then rerun the same command.")
            break
    if sim:
        print(f"pools: {pools_line(sim.balances())}")
        print("simulated answers stay in .week2_hw03/simulate/ and never reach evidence/.")
    else:
        count = write_live_answers(state, plan, config)
        print(f"{count} live answers in evidence/live_answers.jsonl. Run `python -m week2_hw03 run` to rebuild the evidence.")
    return 0


def write_live_answers(state: dict, plan: list[dict], config: str) -> int:
    """The non-secret part of a live run, for evidence: content, usage, a short run reference, receipt id.

    Only a live run writes here, and only answers to the current requests. The file is left as it is when
    there is nothing to write."""
    if state.get("mode") != "live":
        raise ValueError("only a live run writes evidence/live_answers.jsonl")
    rows = []
    for p in plan:
        entry = state["items"].get(p["item_id"])
        if item_status(entry, p["digest"], config) == "done" and entry.get("content") is not None:
            rows.append({"case_id": p["case_id"], "arm": p["arm"], "content": entry["content"], "usage": entry.get("usage"),
                         "run_ref": state["run_id"][:12], "receipt_id": entry.get("receipt_id"),
                         "request_digest": p["digest"][:16]})
    if rows:
        EVIDENCE.mkdir(exist_ok=True)
        with LIVE_ANSWERS.open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return len(rows)


def practice(item_id: str, *, simulate: bool, confirm: bool, faults: dict | None = None,
             data: Data | None = None) -> int:
    """One attempt from the practice pool for one official item. The protected pool, the official run
    and evidence/ are never touched: the answer is printed and kept only in the private practice log."""
    mode = "simulate" if simulate else "live"
    data = data or Data()
    plan = {p["item_id"]: p for p in plan_live(data, Index(data=data.root))}
    if item_id not in plan:
        print(f"unknown item {item_id}. Practice takes one of the 16 official items, for example rq-d05/retrieved.",
              file=sys.stderr)
        return 2
    p = plan[item_id]
    print(f"{'simulated' if simulate else 'live'} practice: {item_id}, ~{p['input_tokens']} input tokens (course "
          f"estimate), 1 attempt from the {'simulator practice' if simulate else 'shared'} pool, "
          f"at most ${(RESERVE_USD_PER_ATTEMPT if simulate else 0.00062):.5f} reserved")
    print("the simulator protected pool, the official run and evidence/ are not touched" if simulate else
          "practice uses the shared allowance; the official run state and evidence/ are not touched")
    sim = simulator(data, faults) if simulate else None
    if sim:
        print(f"pools: {pools_line(sim.balances())}")
    if not confirm:
        print("nothing sent. Add --confirm to spend one attempt.")
        return 0
    transport = _transport(simulate, sim)
    attempt = f"practice-{secrets.token_hex(5)}"
    key = idempotency_key(attempt, p["case_id"], p["arm"], f"{p['digest']}|{config_version(mode)}")
    meta = {"run_id": attempt, "case_id": p["case_id"], "arm": p["arm"], "pool": "practice", "idempotency_key": key}
    outcome, receipt, run, _, _ = _send(transport, data, p, meta)
    print(f"  {item_id:<22} {outcome:<17} receipt={receipt} result={validator_of(run.result)}")
    if run.result.status != "error":
        print(f"  answer: {run.result.answer}")
    log = practice_log(mode)
    log.parent.mkdir(parents=True, exist_ok=True)
    (PRIVATE / ".gitignore").write_text("*\n", encoding="utf-8")
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"attempt": attempt, "item_id": item_id, "state": outcome, "receipt_id": receipt,
                                 "validator": validator_of(run.result), "usage": run.usage}, ensure_ascii=False) + "\n")
    if outcome == "unknown":
        print("outcome unknown: this practice attempt stays held until it is settled.")
    if sim:
        print(f"pools: {pools_line(sim.balances())}")
    return 0


# --------------------------------------------------------------------------- preflight

DATA_FILES = ("cases.jsonl", "pairs.json", "diagnostics.jsonl", "recordings/staff.jsonl", "section_facts.json",
              "fact_vocabulary.json", "answer_templates.json", "bookings.json", "index/heading_aware.jsonl",
              "fixtures/e5_vectors.json", "fixtures/fixture_manifest.json")


def preflight(live: bool, data: Data | None = None) -> int:
    """Free checks before any live attempt: no inference call is ever made here."""
    import urllib.error
    import urllib.request

    from .config import gateway_settings

    checks: list[tuple[str, bool, str]] = []
    missing = [f for f in DATA_FILES if not (DATA / f).exists()]
    if not missing:
        manifest = json.loads((DATA / "fixtures" / "fixture_manifest.json").read_text(encoding="utf-8"))
        digest = hashlib.sha256((DATA / "fixtures" / "e5_vectors.json").read_bytes()).hexdigest()
        ok = digest == manifest["item_subset"]["sha256"]
        checks.append(("local fixtures", ok, "all present, vectors match the manifest" if ok else "vectors changed"))
    else:
        checks.append(("local fixtures", False, f"missing {', '.join(missing)}"))
    data = data or Data()
    try:
        plan = plan_live(data, Index(data=data.root))
        largest = max(plan, key=lambda p: p["input_tokens"])
        limit = 2400 if live else MAX_INPUT_TOKENS
        ok = largest["input_tokens"] <= limit
        checks.append(("prompt size", ok, f"largest {largest['input_tokens']} of {limit} by the course "
                                           f"estimate ({largest['item_id']}); the gateway checks its own count"))
    except NotImplementedError as exc:
        plan = None
        checks.append(("prompt size", False, f"not ready yet: {exc} is not implemented"))
    if plan is not None:
        mode = "live" if live else "simulate"
        state, config = load_run(mode), config_version(mode)
        done = sum(1 for p in plan if item_status(state["items"].get(p["item_id"]), p["digest"], config) == "done")
        checks.append((f"{mode} run state", True, f"{done} of {len(plan)} official items answered for the current requests"))
    if live:
        try:
            settings = gateway_settings()
        except RuntimeError as exc:
            checks.append(("gateway settings", False, str(exc)))
            settings = None
        if settings is not None:
            good_url = settings.base_url.startswith("https://")
            checks.append(("gateway settings", good_url, "https URL and key present" if good_url else "the URL must use https"))
            if good_url:
                checks.extend(_gateway_checks(settings, urllib.request, urllib.error))
    else:
        sim = simulator(data)
        checks.append(("pools (simulator)", True, pools_line(sim.balances())))
        checks.append(("cohort (simulator)", True, f"${sim.cohort()['left_usd']:.4f} left of ${sim.cohort()['limit_usd']:.2f}"))
    for name, ok, detail in checks:
        print(f"{'ok  ' if ok else 'FAIL'} {name:<18} {detail}")
    print("no inference call was made")
    return 0 if all(ok for _, ok, _ in checks) else 1


def _gateway_checks(settings, request_mod, error_mod) -> list[tuple[str, bool, str]]:
    """Check the live gateway identity, shared allowance, model and budgets."""
    request = request_mod.Request(f"{settings.base_url}/preflight", headers={"Authorization": f"Bearer {settings.api_key}"})
    try:
        with request_mod.urlopen(request, timeout=10) as response:
            info = json.loads(response.read().decode("utf-8"))
    except error_mod.HTTPError as exc:
        return [("identity", False, "key rejected" if exc.code in (401, 403) else f"gateway answered {exc.code}")]
    except (error_mod.URLError, TimeoutError, ValueError) as exc:
        return [("endpoint", False, f"not reachable: {exc}")]
    checks = [("identity", True, "accepted")]
    remaining = info.get("attempts_remaining")
    pool = info.get("pool")
    checks.append(("shared allowance", pool == "shared" and type(remaining) is int,
                   f"{remaining} calls remaining" if pool == "shared" and type(remaining) is int else "not reported"))
    model = info.get("model")
    checks.append(("model", model == settings.model, f"{model} (COURSE_MODEL is {settings.model})"))
    for key, label in (("student_remaining_micro_usd", "student budget"),
                       ("cohort_remaining_micro_usd", "cohort budget")):
        value = info.get(key)
        checks.append((label, type(value) is int and value >= 0,
                       f"${value / 1_000_000:.6f} remaining" if type(value) is int else "not reported"))
    checks.append(("live token limits", True, "input 2400, output 512; enforced by the gateway"))
    return checks

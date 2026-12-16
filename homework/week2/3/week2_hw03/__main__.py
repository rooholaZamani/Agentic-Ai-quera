"""Command line. Provided: do not edit.

    python -m week2_hw03 run                                   offline: staff recordings and scripted runs
    python -m week2_hw03 case rq-d03/retrieved                 one trace from the offline run
    python -m week2_hw03 preflight [--live]                    free checks, never an inference call
    python -m week2_hw03 run --simulate [--confirm] [--retry-unknown] [--new-run] [--fault rq-d05/retrieved=timeout]
    python -m week2_hw03 practice rq-d05/retrieved --simulate|--live [--confirm]
    python -m week2_hw03 run --live [--confirm] [--retry-unknown] [--new-run]
    python -m week2_hw03 gateway status | reconcile <receipt> --billed|--not-billed | reset
    python -m week2_hw03 handoff                               a Week 1 intake record through the answer component

Live official and practice calls share one allowance. The simulator uses separate pools.
Practice never changes the official run state or evidence/.
Live and simulated runs keep separate state in .week2_hw03/live/ and .week2_hw03/simulate/.
gateway ... works on the local simulator only; reset never touches the live state.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys

from . import runner


def _faults(items: list[str]) -> dict:
    return dict(f.split("=", 1) for f in items)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m week2_hw03")
    sub = parser.add_subparsers(dest="command", required=True)
    pf = sub.add_parser("preflight", help="free checks: fixtures, prompt size, settings, identity, pools and caps")
    pf.add_argument("--live", action="store_true", help="also check the course gateway (still no inference)")
    r = sub.add_parser("run", help="offline evaluation, or the official live/simulated gateway run")
    mode = r.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--simulate", action="store_true")
    r.add_argument("--confirm", action="store_true")
    r.add_argument("--new-run", action="store_true")
    r.add_argument("--retry-unknown", action="store_true")
    r.add_argument("--fault", action="append", default=[], help="simulator only: ITEM=timeout or ITEM=refused")
    pr = sub.add_parser("practice", help="one practice attempt for one official item")
    pr.add_argument("item_id")
    pmode = pr.add_mutually_exclusive_group(required=True)
    pmode.add_argument("--live", action="store_true")
    pmode.add_argument("--simulate", action="store_true")
    pr.add_argument("--confirm", action="store_true")
    pr.add_argument("--fault", action="append", default=[], help="simulator only: ITEM=timeout or ITEM=refused")
    sub.add_parser("handoff", help="the Week 1 intake record of data/fixtures/week1_handoff.json, answered offline")
    c = sub.add_parser("case", help="one trace from the offline evaluation")
    c.add_argument("item_id")
    g = sub.add_parser("gateway", help="the local gateway simulator")
    g.add_argument("action", choices=["status", "reconcile", "reset"])
    g.add_argument("receipt", nargs="?")
    billed = g.add_mutually_exclusive_group()
    billed.add_argument("--billed", action="store_true")
    billed.add_argument("--not-billed", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "preflight":
        return runner.preflight(args.live)
    if args.command == "practice":
        try:
            return runner.practice(args.item_id, simulate=args.simulate, confirm=args.confirm, faults=_faults(args.fault))
        except RuntimeError as exc:
            print(f"practice stopped before sending anything: {exc}", file=sys.stderr)
            return 2
    if args.command == "run":
        if args.live or args.simulate:
            try:
                return runner.live_run(simulate=args.simulate, confirm=args.confirm, new_run=args.new_run,
                                       retry_unknown=args.retry_unknown, faults=_faults(args.fault))
            except RuntimeError as exc:
                print(f"live run stopped before sending anything: {exc}", file=sys.stderr)
                return 2
        traces, rows = runner.run_all()
        runner.write_evidence(traces, rows)
        modes = sorted({r["mode"] for r in rows})
        print(f"wrote evidence/pairs.csv ({len(rows)} rows, {', '.join(modes)}) and evidence/traces.jsonl "
              f"({len(traces)} traces)")
        for row in rows:
            print(f"  {row['case_id']:<7} {row['arm']:<9} {row['answer_status']:<22} supported={row['answer_supported']:<3} "
                  f"stage={row['failure_stage']}")
        return 0
    if args.command == "handoff":
        from .gateway import ReplayChatModel
        from .policy import HANDOFF_FIXTURE, answer_policy_question

        fixture = json.loads(HANDOFF_FIXTURE.read_text(encoding="utf-8"))
        answer = answer_policy_question(fixture["message"], fixture["intake"], fixture["as_of"],
                                        ReplayChatModel(recording=fixture["recording"]))
        print(f"intake {json.dumps(fixture['intake'], ensure_ascii=False)}")
        print(f"scope {answer.scope}, booking {answer.booking_id}, {len(answer.packed)} excerpts, {answer.validator}")
        print(f"answer: {answer.answer}")
        return 0
    if args.command == "case":
        traces, _ = runner.run_all()
        trace = next((t for t in traces if t["item_id"] == args.item_id), None)
        if trace is None:
            print(f"unknown item {args.item_id}", file=sys.stderr)
            return 2
        print(json.dumps(trace, ensure_ascii=False, indent=1))
        return 0
    data = runner.Data()
    sim = runner.simulator(data)
    if args.action == "status":
        print(json.dumps({"pools": sim.balances(), "cohort": sim.cohort()}, indent=1))
        for receipt in sim.state["receipts"].values():
            print(f"  {receipt['receipt_id']} {receipt['pool']:<9} {receipt['case_id']}/{receipt['arm']} {receipt['state']} "
                  f"${receipt['charged_usd']:.6f}")
    elif args.action == "reconcile":
        if not args.receipt or not (args.billed or args.not_billed):
            print("usage: gateway reconcile <receipt> --billed|--not-billed", file=sys.stderr)
            return 2
        try:
            receipt = sim.reconcile(args.receipt, billed=args.billed)
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        print(f"{receipt['receipt_id']} {receipt['case_id']}/{receipt['arm']}: {receipt['state']}. "
              "Resend it on purpose with --retry-unknown.")
    else:
        shutil.rmtree(runner.mode_dir("simulate"), ignore_errors=True)
        print("simulator, simulated run and simulated practice log removed. The live state was not touched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

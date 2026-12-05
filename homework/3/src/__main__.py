"""Command line. Provided: do not edit.

    python -m src suite                     run every scripted conversation, write evidence/
    python -m src case sc-01                run one conversation and print its trace
    python -m src live --case lv-01         preview one live run (sends nothing)
    python -m src live --case lv-01 --confirm
                                            send it, unless the case already has a completed recorded run
    python -m src live --case lv-01 --again --confirm
                                            record one more run of a case on purpose (lv-01-r2, lv-01-r3, ...)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import DATA


def _rel(path) -> str:
    """A path as the learner typed it: relative to the current folder when possible."""
    try:
        return str(Path(path).resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("suite", help="run the scripted suite and write the evidence files")
    one = sub.add_parser("case", help="run one scripted conversation")
    one.add_argument("case_id")
    live = sub.add_parser("live", help="one live run of a live case (up to 4 model turns)")
    live.add_argument("--case", required=True)
    live.add_argument("--confirm", action="store_true")
    live.add_argument("--again", action="store_true", help="record one more run even if the case has a completed one")
    args = parser.parse_args(argv)

    from .runner import read_jsonl, run_conversation, suite_results, trace_lines, write_evidence

    if args.command == "suite":
        results = suite_results()
        outcomes, traces = write_evidence(results)
        for r in results:
            print(f"{r.case_id:<10} {r.mode:<16} {r.status:<13} {r.reason:<22} turns={r.model_turns} attempts={r.tool_attempts}")
        print(f"wrote {_rel(outcomes)} and {_rel(traces)}")
    elif args.command == "case":
        conv = next(c for c in read_jsonl(DATA / "conversations.jsonl") if c["case_id"] == args.case_id)
        result = run_conversation(conv)
        print("\n".join(trace_lines(result)))
    else:
        from .runner import run_live

        cases = {c["case_id"]: c for c in read_jsonl(DATA / "live_cases.jsonl")}
        if args.case not in cases:
            print(f"unknown live case {args.case}: choose one of {', '.join(cases)}", file=sys.stderr)
            return 2
        try:
            summary = run_live(cases[args.case], args.confirm, args.again)
        except (ImportError, RuntimeError) as exc:
            print(f"live run stopped before sending anything: {exc}. Install requirements-live.txt and fill .env "
                  "(see .env.example).", file=sys.stderr)
            return 2
        return 1 if summary["failed"] else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

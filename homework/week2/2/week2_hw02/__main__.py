"""Command line. Provided: do not edit.

    python -m week2_hw02 run --variant hybrid_reranked [--rrf-k 60] [--case rq-d03]
    python -m week2_hw02 freeze --variant hybrid_reranked [--rrf-k 60]
    python -m week2_hw02 evaluate
    python -m week2_hw02 score
"""

from __future__ import annotations

import argparse
import json

from . import runner
from .config import RRF_K, VARIANTS, make_config
from .index import ROOT, Index


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m week2_hw02")
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="show every stage of one variant on development cases")
    r.add_argument("--variant", required=True, choices=VARIANTS)
    r.add_argument("--rrf-k", type=int, default=RRF_K)
    r.add_argument("--case")
    r.add_argument("--backend", default="local", choices=["local", "chroma"])
    f = sub.add_parser("freeze", help="write config/frozen.json from development results")
    f.add_argument("--variant", required=True, choices=VARIANTS)
    f.add_argument("--rrf-k", type=int, default=RRF_K)
    sub.add_parser("evaluate", help="write evidence/ranked_results.jsonl and evidence/retrieval_metrics.csv")
    sub.add_parser("score", help="recompute the development metrics from evidence/ranked_results.jsonl")
    args = parser.parse_args(argv)

    if args.command == "run":
        index = Index(ROOT / "index_store" if args.backend == "chroma" else None, args.backend)
        config = make_config(args.variant, args.rrf_k)
        cases = [c for c in runner.load_cases("dev") if not args.case or c["case_id"] == args.case]
        for case in cases:
            rec = runner.record(index, config, case, runner.run_config(index, config, [case])[case["case_id"]])
            print(f"\n{case['case_id']} {case['question']}  (as_of={case['as_of']}, scope={case['scope']})")
            for stage, ids in rec["stages"].items():
                print(f"  {stage:<9} " + " ".join(i.split(":")[1] for i in ids[:6]))
            print(f"  packed    {rec['packed_sections']}")
            for gold in rec["gold"] or []:
                print(f"  gold {gold['section']}: {gold['ranks']} first={gold['first_stage']} lost={gold['lost_at']}")
        return 0
    if args.command == "freeze":
        print(json.dumps(runner.freeze(args.variant, args.rrf_k), indent=2))
        return 0
    if args.command == "evaluate":
        records, rows = runner.evaluate(frozen=runner.read_frozen())
        runner.write_evidence(records, rows)
        print(f"wrote {len(records)} ranked results and {len(rows)} metric rows")
        if runner.read_frozen() is None:
            print("no config/frozen.json yet: held-out inputs were not run")
        return 0
    if args.command == "score":
        rows, written = runner.score()
        for row in rows:
            if row["slice"] == "all":
                print(f"{row['config_id']:<22} recall@5={row['recall_at_5']} mrr@5={row['mrr_at_5']} "
                      f"pairs={row['pair_context_share']} coverage_failures={row['coverage_failures']}")
        same = rows == [w for w in written if w["split"] == "dev"]
        print("matches evidence/retrieval_metrics.csv" if same else "DIFFERS from evidence/retrieval_metrics.csv")
        return 0 if same else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

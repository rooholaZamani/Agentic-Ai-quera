"""Command line. Provided: do not edit.

    python -m week2_hw01 build [--updates] [--fresh] [--backend auto|local|chroma]
    python -m week2_hw01 probe rq-d02 [--as-of 2026-11-02] [--scope R-17] [--backend ...]
    python -m week2_hw01 check-inputs
    python -m week2_hw01 evidence
"""

from __future__ import annotations

import argparse
import sys

from . import runner


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m week2_hw01")
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="import the corpus into index_store/ (both recipes)")
    b.add_argument("--updates", action="store_true", help="also apply data/corpus/updates_manifest.json")
    b.add_argument("--fresh", action="store_true", help="delete both collections first")
    b.add_argument("--backend", default="auto", choices=["auto", "local", "chroma"])
    p = sub.add_parser("probe", help="top 5 of both recipes for one probe, from index_store/")
    p.add_argument("case_id")
    p.add_argument("--as-of")
    p.add_argument("--scope")
    p.add_argument("--backend", default="auto", choices=["auto", "local", "chroma"])
    sub.add_parser("check-inputs", help="compare your chunk texts with the inputs the staff vectors cover")
    e = sub.add_parser("evidence", help="rebuild in a temporary store and write evidence/")
    e.add_argument("--backend", default="local", choices=["local", "chroma"])
    args = parser.parse_args(argv)

    if args.command == "build":
        store = runner.open_store(runner.STORE, args.backend, fresh=args.fresh)
        report = runner.build(store, updates=args.updates)
        print(f"backend: {store.backend}, store: {runner.STORE}")
        for row in report:
            print(f"{row['recipe']:<14} {row['doc']:<14} {row['status']:<12} added={row['added']} "
                  f"updated={row['updated']} removed={row['removed']} kept={row['kept']}")
        for recipe in ("fixed_window", "heading_aware"):
            print(f"{recipe}: {store.collection(recipe).count()} chunks")
        return 0
    if args.command == "probe":
        from .normalize import normalize_search_text
        from .retrieval import excerpt, search

        probe = next((p for p in runner.probes() if p["case_id"] == args.case_id), None)
        if probe is None:
            print(f"unknown probe {args.case_id}", file=sys.stderr)
            return 2
        store = runner.open_store(runner.STORE, args.backend)
        vector = runner.embedder().embed_query(normalize_search_text(probe["question"]))
        as_of, scope = args.as_of or probe["as_of"], args.scope or probe["scope"]
        print(f"{probe['question']}  (as_of={as_of}, scope={scope})")
        for recipe in ("fixed_window", "heading_aware"):
            print(f"\n== {recipe}")
            for rank, hit in enumerate(search(store, recipe, vector, as_of, scope, 5), 1):
                print(f"{rank}. {hit.score:.4f} {hit.id}\n   {' '.join(excerpt(hit).split())[:150]}")
        return 0
    if args.command == "check-inputs":
        problems = runner.input_differences()
        for line in problems:
            print(line)
        print("all chunk texts are covered by the staff vectors" if not problems else f"{len(problems)} differences")
        return 1 if problems else 0
    if args.command == "evidence":
        manifest, rows = runner.evidence(args.backend)
        runner.write_evidence(manifest, rows)
        print(f"wrote evidence/index_manifest.json and evidence/chunk_comparison.csv ({len(rows)} rows)")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

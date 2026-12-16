"""Command line. Provided: do not edit.

    python -m src evidence            write evidence/tool_schemas.json and evidence/routing_and_errors.csv
    python -m src live                preview the live comparison: what is recorded, what is left (sends nothing)
    python -m src live --confirm      send only the pairs not recorded yet (6 attempts in all); stop at the first error
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _rel(path) -> str:
    """A path as the learner typed it: relative to the current folder when possible."""
    try:
        return str(Path(path).resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("evidence", help="write both evidence files")
    live = sub.add_parser("live", help="compare the two catalogues on the three live cases")
    live.add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "evidence":
        from .runner import failure_rows, live_rows, replay_rows, summary_markdown, write_matrix, write_schemas

        rows = replay_rows() + failure_rows() + live_rows()
        print(f"wrote {_rel(write_schemas())}")
        print(f"wrote {len(rows)} rows to {_rel(write_matrix(rows))}")
        print(summary_markdown(rows))
    else:
        from .runner import run_live

        try:
            summary = run_live(args.confirm)
        except (ImportError, RuntimeError) as exc:
            print(f"live run stopped before sending anything: {exc}. Install requirements-live.txt and fill .env "
                  "(see .env.example).", file=sys.stderr)
            return 2
        return 1 if summary["failed"] else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Evaluation runs, the two evidence files, the frozen configuration and offline scoring. Provided: do not edit."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .config import RRF_K, VARIANTS, make_config
from .index import DATA, ROOT, Index

EVIDENCE = ROOT / "evidence"
FROZEN = ROOT / "config" / "frozen.json"
METRIC_COLUMNS = ["config_id", "variant", "rrf_k", "split", "slice", "cases", "answerable", "recall_at_5", "mrr_at_5",
                  "pair_cases", "pair_context_share", "coverage_failures", "unanswerable", "unanswerable_packed"]


def load_cases(split: str, data: Path = DATA) -> list[dict]:
    path = data / "cases" / f"{split}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_frozen(path: Path = FROZEN) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return make_config(data["variant"], int(data.get("rrf_k", RRF_K)))


def run_config(index: Index, config: dict, cases: list[dict]) -> dict[str, dict]:
    from .ranking import run_case

    return {c["case_id"]: run_case(index, c, config) for c in cases}


def record(index: Index, config: dict, case: dict, run: dict) -> dict:
    from .eligibility import eligible_where
    from .metrics import gold_trace

    sections = []
    for cid in run["ranked"]:
        sec = index.section_of(cid)
        if sec not in sections:
            sections.append(sec)
    labelled = "required" in case
    return {
        "config_id": config["config_id"], "variant": config["variant"], "rrf_k": config["rrf_k"],
        "split": case["split"], "case_id": case["case_id"], "question": case["question"], "as_of": case["as_of"],
        "scope": case["scope"], "filter": eligible_where(case["as_of"], case["scope"]), "stages": run["stages"],
        "ranked": run["ranked"], "ranked_sections": sections[:5], "packed": run["packed"],
        "packed_sections": [index.section_of(cid) for cid in run["packed"]],
        "gold": gold_trace(index, run, config["variant"], case["required"]) if labelled else None,
    }


def metric_rows(index: Index, config: dict, runs: dict[str, dict], cases: list[dict], split: str) -> list[dict]:
    from .metrics import summarize

    head = {"config_id": config["config_id"], "variant": config["variant"], "rrf_k": str(config["rrf_k"]), "split": split}
    return [dict(head, **row) for row in summarize(index, runs, cases)]


def evaluation_configs(frozen: dict | None) -> list[dict]:
    configs = [make_config(v) for v in VARIANTS]
    if frozen and frozen["config_id"] not in {c["config_id"] for c in configs}:
        configs.append(frozen)
    return configs


def evaluate(index: Index | None = None, frozen: dict | None = None, data: Path = DATA) -> tuple[list[dict], list[dict]]:
    """Every configuration on development, and the frozen one (if any) on held-out inputs."""
    index = index or Index(data=data)
    dev, heldout = load_cases("dev", data), load_cases("heldout", data)
    records, rows = [], []
    for config in evaluation_configs(frozen):
        runs = run_config(index, config, dev)
        records += [record(index, config, c, runs[c["case_id"]]) for c in dev]
        rows += metric_rows(index, config, runs, dev, "dev")
    if frozen:
        runs = run_config(index, frozen, heldout)
        records += [record(index, frozen, c, runs[c["case_id"]]) for c in heldout]
    return records, rows


def write_evidence(records: list[dict], rows: list[dict]) -> None:
    EVIDENCE.mkdir(exist_ok=True)
    with (EVIDENCE / "ranked_results.jsonl").open("w", encoding="utf-8") as handle:
        for rec in records:
            handle.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    with (EVIDENCE / "retrieval_metrics.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=METRIC_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def freeze(variant: str, rrf_k: int = RRF_K, index: Index | None = None) -> dict:
    index = index or Index()
    config = make_config(variant, rrf_k)
    dev = load_cases("dev")
    all_row = metric_rows(index, config, run_config(index, config, dev), dev, "dev")[0]
    frozen = dict(config, frozen_on="dev", dev_recall_at_5=all_row["recall_at_5"], dev_mrr_at_5=all_row["mrr_at_5"])
    FROZEN.parent.mkdir(exist_ok=True)
    FROZEN.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    return frozen


def score(index: Index | None = None) -> tuple[list[dict], list[dict]]:
    """Recompute the development metrics from evidence/ranked_results.jsonl alone (no retrieval)."""
    index = index or Index()
    dev = load_cases("dev")
    records = [json.loads(line) for line in (EVIDENCE / "ranked_results.jsonl").read_text(encoding="utf-8").splitlines()
               if line.strip()]
    rows, by_config = [], {}
    for rec in records:
        if rec["split"] == "dev":
            by_config.setdefault((rec["config_id"], rec["variant"], rec["rrf_k"]), {})[rec["case_id"]] = rec
    for (config_id, variant, rrf_k), runs in by_config.items():
        config = {"config_id": config_id, "variant": variant, "rrf_k": rrf_k}
        rows += metric_rows(index, config, runs, dev, "dev")
    with (EVIDENCE / "retrieval_metrics.csv").open(encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle))
    return rows, written

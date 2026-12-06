"""Pick a model from the frozen profiles under the course constraints."""

from __future__ import annotations

_EPS = 1e-12


def worst_case_cost(profile: dict, constraints: dict) -> float:
    """Cost of one attempt that uses the full input budget and the full output limit."""
    return (constraints["max_input_tokens"] * profile["input_usd_per_million"]
            + constraints["max_output_tokens"] * profile["output_usd_per_million"]) / 1_000_000


def recommend_model(profiles: list[dict], constraints: dict) -> dict:
    eligible, rejected = [], {}
    for p in profiles:
        cost = worst_case_cost(p, constraints)
        reasons = []
        if cost > constraints["max_cost_per_attempt_usd"] + _EPS:
            reasons.append("cost")
        if p["schema_validity"] < constraints["min_schema_validity"]:
            reasons.append("schema_validity")
        if p["p95_latency_ms"] > constraints["max_p95_latency_ms"]:
            reasons.append("latency")
        if reasons:
            rejected[p["profile_id"]] = reasons
        else:
            eligible.append((p, cost))
    # [check] tie-break: highest intent accuracy, then lowest cost
    eligible.sort(key=lambda pc: (-pc[0]["intent_accuracy"], pc[1]))
    best = eligible[0][0]["profile_id"] if eligible else None
    return {"profile_id": best, "eligible": [p["profile_id"] for p, _ in eligible], "rejected": rejected}

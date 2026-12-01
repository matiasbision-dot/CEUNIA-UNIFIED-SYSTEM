"""Commercial hypothesis rubric v0.4.1 with normalized weights.

The rubric is a prioritization aid based on authored assumptions, not market evidence.
Monte Carlo win rates describe sensitivity to those assumptions, not market probability.
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics

VERSION = "CEUNIA-COMMERCIAL-EVOLUTION-0.4.1"
SEED = 20261018
N_SIM = 50_000
RAW_WEIGHTS = {
    "buyer_pain": 0.18, "mvp_speed": 0.16, "measurable_roi": 0.17,
    "differentiation": 0.12, "repeatability": 0.12, "sales_access": 0.10,
    "delivery_ease": 0.07, "evidence_fit": 0.08,
}
WEIGHT_TOTAL = sum(RAW_WEIGHTS.values())
WEIGHTS = {key: value / WEIGHT_TOTAL for key, value in RAW_WEIGHTS.items()}

HYPOTHESES = {
    "AI evaluation + audit observatory": {
        "scores": {"buyer_pain": 4.5, "mvp_speed": 4.5, "measurable_roi": 4.5, "differentiation": 3.5,
                   "repeatability": 4.5, "sales_access": 3.5, "delivery_ease": 4.0, "evidence_fit": 4.5},
        "pricing_hypothesis_usd_not_validated": [3000, 10000],
    },
    "Inter-IA orchestration layer": {
        "scores": {"buyer_pain": 4.0, "mvp_speed": 3.0, "measurable_roi": 4.0, "differentiation": 4.5,
                   "repeatability": 4.0, "sales_access": 3.0, "delivery_ease": 2.5, "evidence_fit": 3.0},
        "pricing_hypothesis_usd_not_validated": [5000, 20000],
    },
    "Adaptive learning / drift recovery module": {
        "scores": {"buyer_pain": 3.5, "mvp_speed": 3.0, "measurable_roi": 4.0, "differentiation": 4.0,
                   "repeatability": 3.5, "sales_access": 2.5, "delivery_ease": 2.5, "evidence_fit": 2.5},
        "pricing_hypothesis_usd_not_validated": [4000, 15000],
    },
}


def weighted_score(scores: dict[str, float]) -> float:
    if set(scores) != set(WEIGHTS):
        raise ValueError("score keys must match the rubric dimensions exactly")
    if any(isinstance(v, bool) or not 1.0 <= float(v) <= 5.0 for v in scores.values()):
        raise ValueError("all rubric scores must be in the 1–5 range")
    return sum(float(scores[key]) * WEIGHTS[key] for key in WEIGHTS)


def _sha(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run(seed: int = SEED, n_sim: int = N_SIM) -> dict:
    if n_sim < 1:
        raise ValueError("n_sim must be positive")
    rng = random.Random(seed)
    base = {name: weighted_score(item["scores"]) for name, item in HYPOTHESES.items()}
    wins = {name: 0 for name in HYPOTHESES}
    ranks = {name: [] for name in HYPOTHESES}
    for _ in range(n_sim):
        trial = {
            name: weighted_score({
                key: max(1.0, min(5.0, value + rng.uniform(-0.6, 0.6)))
                for key, value in item["scores"].items()
            })
            for name, item in HYPOTHESES.items()
        }
        wins[max(trial, key=trial.get)] += 1
        for rank, name in enumerate(sorted(trial, key=trial.get, reverse=True), 1):
            ranks[name].append(rank)
    rows = []
    for name, item in HYPOTHESES.items():
        rows.append({
            "hypothesis": name,
            "weighted_score_1_to_5_normalized": round(base[name], 4),
            "win_rate_under_score_perturbation": round(wins[name] / n_sim, 4),
            "mean_rank_under_perturbation": round(statistics.mean(ranks[name]), 3),
            "pricing_hypothesis_usd_not_validated": item["pricing_hypothesis_usd_not_validated"],
        })
    rows.sort(key=lambda row: row["weighted_score_1_to_5_normalized"], reverse=True)
    content = {
        "version": VERSION, "seed": seed, "simulations": n_sim,
        "raw_weight_sum": WEIGHT_TOTAL, "normalized_weights": WEIGHTS,
        "candidate_results": rows, "recommended_first_experiment_hypothesis": rows[0]["hypothesis"],
        "interpretation": "Sensitivity to subjective assumptions only; not a real-world probability or evidence of demand.",
        "limitations": [
            "Scores and weights are authored assumptions, not buyer research.",
            "Pricing ranges are unvalidated hypotheses, not observed market quotes.",
            "No revenue, customer demand, ROI, uniqueness, or defensibility is established.",
        ],
    }
    return {**content, "report_sha256": _sha(content)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))

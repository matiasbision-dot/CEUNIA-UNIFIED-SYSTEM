"""Deterministic synthetic rehearsal for the CEUNIA meta-learning engine.

Synthetic outcomes test mechanics and reproducibility only. They are not
evidence that the method improves real human or AI learning.
Run: python experiments/meta_learning_benchmark.py
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

from meta_learning_engine import Episode, EpisodeMemory, compare_strategies, punto_albedrio_review

STRATEGIES = ("alpha", "beta")


def outcome(rng, family, strategy, regime):
    # Two strategies have different strengths across task families.
    base = {
        ("logic", "alpha"): 0.25, ("logic", "beta"): 0.43,
        ("creative", "alpha"): 0.46, ("creative", "beta"): 0.27,
        ("transfer", "alpha"): 0.48, ("transfer", "beta"): 0.29,
    }[(family, strategy)]
    if regime == "shift":
        base = 0.72 - base
    return max(0.01, base + rng.gauss(0, 0.035))


def make_split(seed, split, n, families):
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        family = rng.choice(families)
        regime = rng.choice(("stable", "shift"))
        values = {s: outcome(rng, family, s, regime) for s in STRATEGIES}
        rows.append((f"{split}-{seed}-{i}", family, regime, values))
    rng.shuffle(rows)
    return rows


def run_seed(seed):
    train = make_split(seed + 1000, "train", 24, ("logic", "creative"))
    validation = make_split(seed + 2000, "validation", 24, ("logic", "creative"))
    test = make_split(seed + 3000, "test", 32, ("logic", "creative"))
    transfer = make_split(seed + 4000, "transfer", 24, ("transfer",))
    memory = EpisodeMemory()
    for split_rows in (train, validation):
        split = "train" if split_rows is train else "validation"
        for task_id, family, regime, values in split_rows:
            for strategy, loss in values.items():
                memory.add(Episode(f"{task_id}-{strategy}", family, strategy,
                                   loss, cost=1.0, split=split, context=regime))

    last_task_winner = min(STRATEGIES, key=lambda s: validation[-1][3][s])
    comparison = compare_strategies(memory, min_episodes=3, split="validation")
    meta_winner = comparison["best"]
    pa = punto_albedrio_review(memory, "alpha", min_episodes=3,
                               minimum_relative_gain=0.05)
    pa_winner = pa.selected_strategy

    selected = {
        "fixed": "alpha",
        "direct_adaptation": last_task_winner,
        "meta_learning": meta_winner,
        "meta_learning_pa": pa_winner,
    }

    def score(rows, strategy):
        values = [item[3][strategy] for item in rows]
        return sum(values) / len(values)

    return {
        arm: {
            "selected_strategy": strategy,
            "test_mean_loss": score(test, strategy),
            "transfer_mean_loss": score(transfer, strategy),
        }
        for arm, strategy in selected.items()
    }


def main():
    per_seed = {str(seed): run_seed(seed) for seed in range(32)}
    arms = ("fixed", "direct_adaptation", "meta_learning", "meta_learning_pa")
    summary = {}
    baseline_test = [per_seed[str(s)]["fixed"]["test_mean_loss"] for s in range(32)]
    baseline_transfer = [per_seed[str(s)]["fixed"]["transfer_mean_loss"] for s in range(32)]
    for arm in arms:
        test = [per_seed[str(s)][arm]["test_mean_loss"] for s in range(32)]
        transfer = [per_seed[str(s)][arm]["transfer_mean_loss"] for s in range(32)]
        paired_test = [x - b for x, b in zip(test, baseline_test)]
        paired_transfer = [x - b for x, b in zip(transfer, baseline_transfer)]
        def paired_stats(values):
            mean = statistics.mean(values)
            se = statistics.stdev(values) / (len(values) ** 0.5) if len(values) > 1 else 0.0
            return {
                "mean_difference_vs_fixed": mean,
                "approx_95pct_ci": [mean - 1.96 * se, mean + 1.96 * se],
                "wins_vs_fixed": sum(v < 0 for v in values),
                "losses_vs_fixed": sum(v > 0 for v in values),
                "ties_vs_fixed": sum(v == 0 for v in values),
            }
        summary[arm] = {
            "mean_test_loss": statistics.mean(test),
            "mean_transfer_loss": statistics.mean(transfer),
            "n_seeds": len(test),
            "paired_test_vs_fixed": paired_stats(paired_test),
            "paired_transfer_vs_fixed": paired_stats(paired_transfer),
        }
    payload = {
        "experiment": "CEUNIA_METALEARNING_SYNTHETIC_REHEARSAL_V1",
        "status": "synthetic_mechanics_rehearsal_not_efficacy_evidence",
        "seeds": list(range(32)),
        "summary": summary,
        "per_seed": per_seed,
        "limitations": [
            "Synthetic task outcomes only; no human participants or deployed AI.",
            "Candidate outcomes are available to the selector during train/validation.",
            "This rehearsal does not establish causal superiority or real-world transfer.",
            "Transfer results are descriptive and generated from a separate synthetic family.",
        ],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["report_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    output = Path("/tmp/ceunia_meta_learning_synthetic_report.json")
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(output), "sha256": payload["report_sha256"], "summary": summary}, indent=2))


if __name__ == "__main__":
    main()

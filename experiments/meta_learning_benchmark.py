"""Deterministic synthetic rehearsal for the CEUNIA meta-learning engine.

This benchmark compares global selection with context-aware adaptation.
Synthetic outcomes test mechanics and reproducibility only, not real-world
learning efficacy. Holdout tasks are never used for policy selection.
Run: python experiments/meta_learning_benchmark.py
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

try:
    from .meta_learning_engine import (
        Episode, EpisodeMemory, compare_strategies, punto_albedrio_review,
    )
except ImportError:  # Support direct execution: python experiments/meta_learning_benchmark.py
    from meta_learning_engine import (
        Episode, EpisodeMemory, compare_strategies, punto_albedrio_review,
    )

STRATEGIES = ("alpha", "beta")


def outcome(rng, family, strategy, regime):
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


def context_key(row):
    return (row[1], row[2])


def best_strategy(losses):
    return min(STRATEGIES, key=lambda strategy: (losses[strategy], strategy))


def select_context_policy(rows, *, fallback):
    """Fit a family/regime policy using only the supplied development rows."""
    grouped = {}
    for row in rows:
        key = context_key(row)
        bucket = grouped.setdefault(key, {s: [] for s in STRATEGIES})
        for strategy in STRATEGIES:
            bucket[strategy].append(row[3][strategy])
    policy = {
        key: best_strategy({s: statistics.mean(values[s]) for s in STRATEGIES})
        for key, values in grouped.items()
    }
    return policy, fallback


def select_latest_context_policy(rows, *, fallback):
    """Online-style comparator: use latest observed validation case per context."""
    latest = {}
    for row in rows:
        latest[context_key(row)] = best_strategy(row[3])
    return latest, fallback


def evaluate_policy(rows, policy, fallback):
    selected = [policy.get(context_key(row), fallback) for row in rows]
    losses = [row[3][strategy] for row, strategy in zip(rows, selected)]
    return {
        "mean_loss": statistics.mean(losses),
        "selected_contexts": len(set(context_key(row) for row in rows)),
        "fallback_tasks": sum(context_key(row) not in policy for row in rows),
    }


def run_seed(seed):
    train = make_split(seed + 1000, "train", 24, ("logic", "creative"))
    validation = make_split(seed + 2000, "validation", 24, ("logic", "creative"))
    test = make_split(seed + 3000, "test", 32, ("logic", "creative"))
    transfer = make_split(seed + 4000, "transfer", 24, ("transfer",))

    memory = EpisodeMemory()
    for split_rows, split in ((train, "train"), (validation, "validation")):
        for task_id, family, regime, values in split_rows:
            for strategy, loss in values.items():
                memory.add(Episode(
                    f"{task_id}-{strategy}", family, strategy, loss,
                    cost=1.0, split=split, context=regime,
                ))

    train_global = {
        strategy: statistics.mean(row[3][strategy] for row in train)
        for strategy in STRATEGIES
    }
    validation_global = compare_strategies(
        memory, min_episodes=3, split="validation"
    )["best"]
    if validation_global is None:
        raise RuntimeError("Validation selector has insufficient evidence")

    train_context, train_fallback = select_context_policy(
        train, fallback=best_strategy(train_global)
    )
    latest_context, latest_fallback = select_latest_context_policy(
        validation, fallback=validation_global
    )
    pa = punto_albedrio_review(
        memory, "alpha", min_episodes=3, minimum_relative_gain=0.05
    )

    policies = {
        "fixed": ({"__all__": "alpha"}, "alpha"),
        "direct_adaptation": (latest_context, latest_fallback),
        "meta_learning_context": (train_context, train_fallback),
        "validation_global_selection": ({"__all__": validation_global}, validation_global),
        "meta_learning_pa": ({"__all__": pa.selected_strategy}, pa.selected_strategy),
    }

    result = {}
    for arm, (policy, fallback) in policies.items():
        if arm == "fixed":
            test_score = statistics.mean(row[3]["alpha"] for row in test)
            transfer_score = statistics.mean(row[3]["alpha"] for row in transfer)
            test_fallbacks = transfer_fallbacks = 0
        else:
            test_eval = evaluate_policy(test, policy, fallback)
            transfer_eval = evaluate_policy(transfer, policy, fallback)
            test_score = test_eval["mean_loss"]
            transfer_score = transfer_eval["mean_loss"]
            test_fallbacks = test_eval["fallback_tasks"]
            transfer_fallbacks = transfer_eval["fallback_tasks"]
        result[arm] = {
            "test_mean_loss": test_score,
            "transfer_mean_loss": transfer_score,
            "test_fallback_tasks": test_fallbacks,
            "transfer_fallback_tasks": transfer_fallbacks,
            "context_policy_size": len(policy) if "__all__" not in policy else 0,
        }
    return result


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


def main():
    seeds = range(32)
    per_seed = {str(seed): run_seed(seed) for seed in seeds}
    arms = (
        "fixed", "direct_adaptation", "meta_learning_context",
        "validation_global_selection", "meta_learning_pa",
    )
    summary = {}
    baseline_test = [per_seed[str(s)]["fixed"]["test_mean_loss"] for s in seeds]
    baseline_transfer = [per_seed[str(s)]["fixed"]["transfer_mean_loss"] for s in seeds]
    for arm in arms:
        test = [per_seed[str(s)][arm]["test_mean_loss"] for s in seeds]
        transfer = [per_seed[str(s)][arm]["transfer_mean_loss"] for s in seeds]
        summary[arm] = {
            "mean_test_loss": statistics.mean(test),
            "mean_transfer_loss": statistics.mean(transfer),
            "n_seeds": len(test),
            "paired_test_vs_fixed": paired_stats(
                [x - b for x, b in zip(test, baseline_test)]
            ),
            "paired_transfer_vs_fixed": paired_stats(
                [x - b for x, b in zip(transfer, baseline_transfer)]
            ),
            "mean_test_fallback_tasks": statistics.mean(
                per_seed[str(s)][arm]["test_fallback_tasks"] for s in seeds
            ),
            "mean_transfer_fallback_tasks": statistics.mean(
                per_seed[str(s)][arm]["transfer_fallback_tasks"] for s in seeds
            ),
        }

    payload = {
        "experiment": "CEUNIA_METALEARNING_SYNTHETIC_REHEARSAL_V2",
        "status": "synthetic_mechanics_rehearsal_not_efficacy_evidence",
        "seeds": list(seeds),
        "policy_definitions": {
            "fixed": "always alpha",
            "direct_adaptation": "latest validation outcome for matching family/regime; global validation fallback",
            "meta_learning_context": "family/regime policy fitted on train split only; global train fallback",
            "validation_global_selection": "single strategy selected by aggregate validation loss",
            "meta_learning_pa": "Punto Albedrío recommendation using validation only",
        },
        "summary": summary,
        "per_seed": per_seed,
        "limitations": [
            "Synthetic task outcomes only; no human participants or deployed AI.",
            "Family/regime contexts are deliberately simple and fully observable.",
            "Context policy is trained only on train; direct adaptation uses validation only.",
            "Test and transfer outcomes are never used to select a strategy.",
            "Transfer family is unseen; fallback behavior is descriptive, not proof of generalization.",
            "This rehearsal does not establish causal superiority or real-world transfer.",
        ],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["report_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    output = Path("/tmp/ceunia_meta_learning_synthetic_report.json")
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(output),
        "sha256": payload["report_sha256"],
        "summary": summary,
    }, indent=2))


if __name__ == "__main__":
    main()

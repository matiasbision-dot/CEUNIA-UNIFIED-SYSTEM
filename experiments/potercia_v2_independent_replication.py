"""Independent, frozen-seed replication of CEUNIA Potercia v2.

Uses the exact implementation from experiments.potercia_v2 and fresh seeds
32..63. No formula, weight, split, or candidate logic is changed here.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from experiments.potercia_v2 import (
    N, TRAIN_END, VALIDATION_END, OOS_START,
    run_baseline_seed, run_seed,
)

SEEDS = tuple(range(32, 64))
ARMS = (
    "Baseline", "Core", "Core+Potercia",
    "Core+MetaPotercia", "Core+Potercia+MetaPotercia",
)
Z_95 = 1.959963984540054
# Bonferroni family-wise alpha=.05 across three two-sided primary contrasts.
Z_BONFERRONI_3 = 2.3939797998185104


def digest(payload) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def interval(values, z=Z_95):
    x = np.asarray(values, dtype=float)
    mean = float(np.mean(x))
    sd = float(np.std(x, ddof=1))
    half = z * sd / math.sqrt(len(x))
    return {
        "mean": mean, "std": sd,
        "ci_low": mean - half, "ci_high": mean + half,
    }


def main():
    per_seed = {arm: [] for arm in ARMS}
    for seed in SEEDS:
        per_seed["Baseline"].append(run_baseline_seed(seed))
        for arm in ARMS[1:]:
            per_seed[arm].append(run_seed(seed, arm))

    results = {}
    for arm, rows in per_seed.items():
        results[arm] = {
            "mae": interval([r["mae"] for r in rows]),
            "mse": interval([r["mse"] for r in rows]),
            "n_seeds": len(rows),
            "mean_choice_switches": float(np.mean(
                [r["choice_switches"] for r in rows]
            )),
        }

    paired = {}
    core = per_seed["Core"]
    for arm in ("Core+Potercia", "Core+MetaPotercia",
                "Core+Potercia+MetaPotercia"):
        diffs = [a["mae"] - b["mae"]
                 for a, b in zip(per_seed[arm], core)]
        row = interval(diffs)
        adjusted = interval(diffs, Z_BONFERRONI_3)
        paired[arm + "_minus_Core_MAE"] = {
            **row,
            "bonferroni_familywise_95_ci_low": adjusted["ci_low"],
            "bonferroni_familywise_95_ci_high": adjusted["ci_high"],
            "wins_vs_core": sum(d < 0 for d in diffs),
            "losses_vs_core": sum(d > 0 for d in diffs),
            "ties_vs_core": sum(d == 0 for d in diffs),
            "relative_mae_change_pct": (
                100.0 * row["mean"] /
                float(np.mean([r["mae"] for r in core]))
            ),
            "per_seed": diffs,
            "interpretation": "negative favors the named arm",
        }

    report = {
        "protocol": {
            "name": "CEUNIA Potercia v2 independent replication",
            "version": "2.0.0-independent-replication",
            "seed_set": "32-63 (fresh, non-overlapping with original 0-31)",
            "seeds": list(SEEDS),
            "n": N,
            "train_end": TRAIN_END,
            "validation_end": VALIDATION_END,
            "oos_start": OOS_START,
            "oos_observations_per_seed": N - OOS_START,
            "arms": list(ARMS),
            "primary_metric": "per-seed OOS MAE",
            "paired_comparator": "Core",
            "confidence_interval": "normal approximation over 32 paired seed values",
            "multiple_comparison_method": (
                "Bonferroni family-wise 95% intervals across 3 two-sided "
                "Core contrasts (z=2.3939797998)"
            ),
            "formulas_weights_windows_and_candidate_logic_changed": False,
            "hyperparameters_tuned_on_replication": False,
            "future_leakage": False,
            "synthetic_data_only": True,
        },
        "results": results,
        "paired_differences": paired,
        "per_seed": {
            arm: [{
                "seed": r["seed"], "mae": r["mae"], "mse": r["mse"],
                "choice_switches": r["choice_switches"],
                "oos_n": r["oos_n"],
                "trace_sha256": r.get("trace_sha256"),
            } for r in rows]
            for arm, rows in per_seed.items()
        },
        "limitations": [
            "Synthetic benchmark only; no real-world predictive claim.",
            "Fresh seeds test reproducibility across generator streams, not external validity.",
            "Normal-approximation intervals are used for paired seed-level differences.",
            "The original v2 implementation is imported unchanged; this runner only changes the seed set and reporting.",
        ],
    }
    report["result_sha256"] = digest(report)
    out = Path("/tmp/ceunia_potercia_v2_replication_32_63.json")
    out.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({
        "protocol": report["protocol"],
        "results": {
            k: {"mae": v["mae"]["mean"], "mse": v["mse"]["mean"]}
            for k, v in results.items()
        },
        "paired_differences": {
            k: {m: v[m] for m in (
                "mean", "ci_low", "ci_high",
                "bonferroni_familywise_95_ci_low",
                "bonferroni_familywise_95_ci_high",
                "wins_vs_core", "losses_vs_core",
                "relative_mae_change_pct",
            )}
            for k, v in paired.items()
        },
        "result_sha256": report["result_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()

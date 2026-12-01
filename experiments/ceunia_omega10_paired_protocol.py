"""CEUNIA Ω10 paired coevolution protocol: synthetic protocol rehearsal only.

Four matched arms share the same generated tasks. This harness validates
measurement, pairing, preregistration and reporting mechanics; it is not a
human study and cannot establish real-world or consciousness claims.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

PROTOCOL = {
    "protocol_id": "CEUNIA-OMEGA10-PAIRED-SYNTHETIC-1.0",
    "arms": ["human_proxy", "ai_proxy", "human_ai_proxy", "human_ai_environment_proxy"],
    "seeds": 20,
    "tasks_per_seed": 500,
    "target": "binary outcome sampled from sigmoid(1.2*x + 0.8*z)",
    "primary_metric": "mean_log_loss",
    "secondary_metrics": ["brier_score", "accuracy", "simulated_cost_units", "simulated_latency_units"],
    "paired_unit": "seed; each arm receives identical generated task outcomes",
    "uncertainty": "normal-approximation 95% CI over paired seed-level differences",
    "evidence_class": "SYNTHETIC_ONLY_NOT_HUMAN_EVIDENCE",
    "exclusions": ["real human participants", "production systems", "subjective consciousness"],
}


def _sigmoid(value: float) -> float:
    value = max(-30.0, min(30.0, value))
    return 1.0 / (1.0 + math.exp(-value))


def _clip(probability: float) -> float:
    return min(1.0 - 1e-12, max(1e-12, probability))


def _metrics(probabilities: list[float], labels: list[int]) -> dict[str, float]:
    n = len(labels)
    losses = [
        -(y * math.log(_clip(p)) + (1 - y) * math.log(1 - _clip(p)))
        for p, y in zip(probabilities, labels)
    ]
    return {
        "mean_log_loss": statistics.fmean(losses),
        "brier_score": statistics.fmean((p - y) ** 2 for p, y in zip(probabilities, labels)),
        "accuracy": statistics.fmean(int((p >= 0.5) == bool(y)) for p, y in zip(probabilities, labels)),
        "n": n,
    }


def _paired_ci(values: list[float]) -> dict[str, float]:
    mean = statistics.fmean(values)
    if len(values) < 2:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    margin = 1.96 * statistics.stdev(values) / math.sqrt(len(values))
    return {"mean": mean, "ci95_low": mean - margin, "ci95_high": mean + margin}


def run_benchmark(seeds: int = 20, tasks_per_seed: int = 500) -> dict[str, Any]:
    if isinstance(seeds, bool) or not isinstance(seeds, int) or seeds < 2:
        raise ValueError("seeds must be an integer >= 2")
    if isinstance(tasks_per_seed, bool) or not isinstance(tasks_per_seed, int) or tasks_per_seed < 30:
        raise ValueError("tasks_per_seed must be an integer >= 30")

    arms = {name: [] for name in PROTOCOL["arms"]}
    paired_differences = {name: [] for name in PROTOCOL["arms"] if name != "human_proxy"}
    seed_summaries = []

    for seed in range(seeds):
        rng = random.Random(seed)
        labels: list[int] = []
        predictions = {name: [] for name in arms}
        for _ in range(tasks_per_seed):
            x, z = rng.gauss(0, 1), rng.gauss(0, 1)
            label = int(rng.random() < _sigmoid(1.2 * x + 0.8 * z))
            labels.append(label)

            # Noisy simulated signals. All four arms receive the same task/label.
            human_score = 0.75 * x + rng.gauss(0, 1.00)
            ai_score = 1.05 * x + rng.gauss(0, 0.55)
            env_score = 1.05 * x + 0.80 * z + rng.gauss(0, 0.45)
            human_p, ai_p, env_p = map(_sigmoid, (human_score, ai_score, env_score))
            predictions["human_proxy"].append(human_p)
            predictions["ai_proxy"].append(ai_p)
            predictions["human_ai_proxy"].append(0.5 * human_p + 0.5 * ai_p)
            predictions["human_ai_environment_proxy"].append(
                0.25 * human_p + 0.25 * ai_p + 0.50 * env_p
            )

        per_seed = {name: _metrics(pred, labels) for name, pred in predictions.items()}
        seed_summaries.append({"seed": seed, "arms": per_seed})
        for name, result in per_seed.items():
            arms[name].append(result)
        baseline = per_seed["human_proxy"]["mean_log_loss"]
        for name in paired_differences:
            paired_differences[name].append(
                baseline - per_seed[name]["mean_log_loss"]
            )

    aggregate = {}
    for name, rows in arms.items():
        aggregate[name] = {
            metric: statistics.fmean(row[metric] for row in rows)
            for metric in ("mean_log_loss", "brier_score", "accuracy")
        }
        aggregate[name]["simulated_cost_units"] = {
            "human_proxy": 1.0, "ai_proxy": 0.7,
            "human_ai_proxy": 1.4, "human_ai_environment_proxy": 1.7,
        }[name]
        aggregate[name]["simulated_latency_units"] = {
            "human_proxy": 1.0, "ai_proxy": 0.5,
            "human_ai_proxy": 1.2, "human_ai_environment_proxy": 1.5,
        }[name]
        aggregate[name]["n_total"] = seeds * tasks_per_seed

    paired = {
        name: {
            **_paired_ci(values),
            "interpretation": "positive means lower log-loss than human_proxy",
            "wins_over_baseline": sum(value > 0 for value in values),
            "paired_seed_count": len(values),
        }
        for name, values in paired_differences.items()
    }
    payload = {
        "protocol": {**PROTOCOL, "seeds": seeds, "tasks_per_seed": tasks_per_seed},
        "aggregate": aggregate,
        "paired_log_loss_gain_vs_human_proxy": paired,
        "seed_summaries": seed_summaries,
        "limitations": [
            "All participants, agents and environments are synthetic proxies.",
            "The generator embeds a known environment signal; this is a protocol smoke test, not discovery.",
            "No causal claim about real humans, AI collaboration, social outcomes or environmental impact.",
            "No subjective consciousness, agency or autonomy is measured.",
            "Simulated cost and latency units are illustrative, not market or production measurements.",
        ],
    }
    payload["content_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tasks-per-seed", type=int, default=500)
    parser.add_argument("--output", default="/tmp/ceunia_omega10_synthetic_report.json")
    args = parser.parse_args()
    report = run_benchmark(args.seeds, args.tasks_per_seed)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "protocol_id": report["protocol"]["protocol_id"],
        "evidence_class": report["protocol"]["evidence_class"],
        "tasks": args.seeds * args.tasks_per_seed,
        "aggregate": report["aggregate"],
        "paired_log_loss_gain_vs_human_proxy": report["paired_log_loss_gain_vs_human_proxy"],
        "content_sha256": report["content_sha256"],
        "report_path": str(output),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

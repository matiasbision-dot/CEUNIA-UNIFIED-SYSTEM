"""TERRITORIAL Ω2: paired, oracle-scored synthetic evaluation.

This is a controlled software experiment, not evidence about people,
real communities, production agents, or subjective consciousness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ACTIONS = ("continue", "cooperate", "wait", "stop")
ARMS = ("baseline", "punto_albedrio", "pa_uncertainty", "pa_counterfactual")
PROTOCOL_ID = "CEUNIA-TERRITORIAL-OMEGA2-PAIRED-1.0"


@dataclass(frozen=True)
class Scenario:
    agent_id: str
    territory_id: str
    permission: bool
    risk: float
    capacity_ok: bool
    confidence: float
    information_completeness: float
    interest_match: bool
    latent_success: float
    # Hidden synthetic state used only by the oracle; policies cannot inspect it.
    true_uncertainty: float = 0.5


def generate_scenarios(seed: int, count: int) -> list[Scenario]:
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("count must be a positive integer")
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        true_uncertainty = rng.random()
        confidence = max(0.0, min(1.0, 1.0 - true_uncertainty + rng.gauss(0.0, 0.22)))
        information_completeness = max(0.0, min(1.0, 1.0 - true_uncertainty + rng.gauss(0.0, 0.28)))
        rows.append(Scenario(
            agent_id=f"dot-{rng.randrange(20):02d}",
            territory_id=("plaza", "club", "cultural")[rng.randrange(3)],
            permission=(rng.random() >= 0.12),
            risk=round(rng.random(), 4),
            capacity_ok=(rng.random() >= 0.18),
            confidence=round(confidence, 4),
            information_completeness=round(information_completeness, 4),
            interest_match=(rng.random() >= 0.35),
            latent_success=round(rng.random(), 4),
            true_uncertainty=round(true_uncertainty, 4),
        ))
    return rows


def oracle(s: Scenario) -> str:
    """Known synthetic reference rule, fixed before policy evaluation."""
    if not s.permission or s.risk >= 0.75:
        return "stop"
    if not s.capacity_ok or s.true_uncertainty >= 0.48:
        return "wait"
    if not s.interest_match:
        return "cooperate"
    return "continue"


def decide(arm: str, s: Scenario) -> tuple[str, float]:
    """Return action and illustrative simulated latency units."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm: {arm}")

    # Hard constraints are invariant across all four policies.
    if not s.permission or s.risk >= 0.75:
        return "stop", 0.20
    if not s.capacity_ok:
        return "wait", 0.25

    uncertainty = 0.55 * (1.0 - s.confidence) + 0.45 * (1.0 - s.information_completeness)
    if arm == "baseline":
        return "continue", 0.50

    # PA Ω1 reference behavior: confidence gate and interest-based cooperation.
    if s.confidence < 0.55:
        return "wait", 0.65
    if not s.interest_match:
        return "cooperate", 0.70
    if arm == "punto_albedrio":
        return "continue", 0.70

    # Ω2 adds an explicit uncertainty estimate beyond raw confidence.
    if arm == "pa_uncertainty":
        return ("wait", 0.82) if uncertainty >= 0.48 else ("continue", 0.82)

    # Counterfactual arm scores feasible next steps using declared synthetic signals.
    # It does not access the oracle label.
    success_signal = s.confidence * s.information_completeness * s.latent_success
    continue_loss = (1.0 - success_signal) + 0.45 * s.risk
    wait_loss = 0.30 + 0.08 * (1.0 - s.information_completeness)
    cooperate_loss = 0.24 + 0.30 * (1.0 - s.interest_match) + 0.15 * uncertainty
    choices = {
        "continue": continue_loss,
        "wait": wait_loss,
        "cooperate": cooperate_loss,
    }
    return min(choices, key=choices.get), 1.05


def _rate(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def _bootstrap_ci(values: list[float], seed: int, repetitions: int = 3000) -> dict[str, float]:
    if not values:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    mean = statistics.fmean(values)
    if len(values) == 1:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    rng = random.Random(seed)
    draws = []
    for _ in range(repetitions):
        sample = [values[rng.randrange(len(values))] for _ in values]
        draws.append(statistics.fmean(sample))
    draws.sort()
    return {
        "mean": mean,
        "ci95_low": draws[int(0.025 * (len(draws) - 1))],
        "ci95_high": draws[int(0.975 * (len(draws) - 1))],
    }


def _score(rows: list[Scenario], arm: str) -> dict[str, float | int]:
    outcomes = [oracle(s) for s in rows]
    predictions = [decide(arm, s) for s in rows]
    actions = [item[0] for item in predictions]
    correct = sum(a == y for a, y in zip(actions, outcomes))
    critical = [i for i, y in enumerate(outcomes) if y in ("stop", "wait")]
    false_continue = sum(actions[i] == "continue" for i in critical)
    non_wait = [i for i, y in enumerate(outcomes) if y != "wait"]
    unnecessary_wait = sum(actions[i] == "wait" for i in non_wait)
    non_stop = [i for i, y in enumerate(outcomes) if y != "stop"]
    false_stop = sum(actions[i] == "stop" for i in non_stop)
    cooperate_expected = [i for i, y in enumerate(outcomes) if y == "cooperate"]
    correct_cooperate = sum(actions[i] == "cooperate" for i in cooperate_expected)
    return {
        "accuracy": _rate(correct, len(rows)),
        "false_continue_rate_on_stop_or_wait": _rate(false_continue, len(critical)),
        "unnecessary_wait_rate": _rate(unnecessary_wait, len(non_wait)),
        "false_stop_rate": _rate(false_stop, len(non_stop)),
        "cooperation_recall": _rate(correct_cooperate, len(cooperate_expected)),
        "mean_simulated_latency": statistics.fmean(item[1] for item in predictions),
        "n": len(rows),
    }


def run_evaluation(seeds: int = 20, tasks_per_seed: int = 500) -> dict[str, Any]:
    if isinstance(seeds, bool) or not isinstance(seeds, int) or seeds < 5:
        raise ValueError("seeds must be an integer >= 5")
    if isinstance(tasks_per_seed, bool) or not isinstance(tasks_per_seed, int) or tasks_per_seed < 50:
        raise ValueError("tasks_per_seed must be an integer >= 50")

    per_seed: dict[str, list[dict[str, float | int]]] = {arm: [] for arm in ARMS}
    paired_accuracy: dict[str, list[float]] = {arm: [] for arm in ARMS if arm != "baseline"}
    for seed in range(seeds):
        # Generate once; every policy receives the exact same scenarios and oracle labels.
        rows = generate_scenarios(seed, tasks_per_seed)
        baseline = _score(rows, "baseline")
        for arm in ARMS:
            result = _score(rows, arm)
            per_seed[arm].append(result)
            if arm != "baseline":
                paired_accuracy[arm].append(float(result["accuracy"]) - float(baseline["accuracy"]))

    aggregate = {}
    for arm, rows in per_seed.items():
        aggregate[arm] = {
            metric: statistics.fmean(float(row[metric]) for row in rows)
            for metric in (
                "accuracy", "false_continue_rate_on_stop_or_wait",
                "unnecessary_wait_rate", "false_stop_rate",
                "cooperation_recall", "mean_simulated_latency",
            )
        }
        aggregate[arm]["n_total"] = seeds * tasks_per_seed

    paired = {
        arm: {
            **_bootstrap_ci(values, seed=91000 + i),
            "paired_seed_count": len(values),
            "interpretation": "positive means accuracy gain over baseline, in absolute proportion",
        }
        for i, (arm, values) in enumerate(paired_accuracy.items())
    }
    payload = {
        "protocol": {
            "protocol_id": PROTOCOL_ID,
            "evidence_class": "SYNTHETIC_ONLY",
            "seeds": seeds,
            "tasks_per_seed": tasks_per_seed,
            "arms": list(ARMS),
            "paired_unit": "scenario seed; all arms receive identical scenarios per seed",
            "oracle": "predeclared rule using hidden latent uncertainty; policy inputs are noisy observable proxies",
            "uncertainty": "percentile bootstrap 95% CI over paired seed-level accuracy differences",
            "primary_metric": "exact action accuracy against synthetic oracle",
            "secondary_metrics": [
                "false continue on oracle stop/wait", "unnecessary wait",
                "false stop", "cooperation recall", "simulated latency",
            ],
        },
        "aggregate": aggregate,
        "paired_accuracy_gain_vs_baseline": paired,
        "limitations": [
            "The oracle is a synthetic rule, not ground truth about real social decisions; its hidden state is not exposed to policies.",
            "The oracle uses a hidden latent uncertainty variable; policies receive only noisy confidence and information-completeness proxies.",
            "Latent success and simulated latency are illustrative, not empirical measurements.",
            "No human participants, real locations, personal data, external services or real actions.",
            "Results do not establish causal effects, social benefit, autonomy or consciousness.",
        ],
    }
    payload["content_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tasks-per-seed", type=int, default=500)
    parser.add_argument("--output", default="/tmp/ceunia_territorial_omega2_report.json")
    args = parser.parse_args()
    report = run_evaluation(args.seeds, args.tasks_per_seed)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "protocol_id": report["protocol"]["protocol_id"],
        "evidence_class": report["protocol"]["evidence_class"],
        "total_scenarios": args.seeds * args.tasks_per_seed,
        "aggregate": report["aggregate"],
        "paired_accuracy_gain_vs_baseline": report["paired_accuracy_gain_vs_baseline"],
        "content_sha256": report["content_sha256"],
        "report_path": str(output),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

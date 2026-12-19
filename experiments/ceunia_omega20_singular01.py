"""CEUNIA Ω20 / SINGULAR-01: paired synthetic benchmark.

This is a protocol rehearsal, not evidence about real human/AI capability.
All policies, task generators, costs and metrics are explicit and synthetic.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import random
from statistics import mean

CONDITIONS = ("C0_individual", "C1_accumulative_memory",
              "C2_evolutionary_memory", "C3_multi_no_admin",
              "C4_multi_meta_admin_pa")


@dataclass(frozen=True)
class Trial:
    seed: int
    episode: int
    family: int
    drifted: bool
    condition: str
    prediction: float
    target: int
    correct: int
    intervention: int
    latency_units: float
    cost_units: float
    shared_error: int | None


def _clip(x: float, lo: float = 0.01, hi: float = 0.99) -> float:
    return max(lo, min(hi, x))


def _sigmoid(x: float) -> float:
    # Stable enough for the deliberately small synthetic score range.
    return 1.0 / (1.0 + pow(2.718281828, -x))


def _task_bank(seed: int, episodes: int):
    """Create common matched tasks for every condition within a seed."""
    rng = random.Random(seed)
    bank = []
    family_bias = {f: rng.uniform(-0.35, 0.35) for f in range(4)}
    for episode in range(episodes):
        family = episode % 4
        drifted = episode >= episodes // 2 and family in (1, 3)
        bias = family_bias[family] * (-1 if drifted else 1)
        target = int(rng.random() < _sigmoid(bias))
        signals = []
        for _ in range(3):
            # Each singular receives a noisy, partially informative signal.
            signals.append((1 if target else -1) * rng.uniform(0.15, 1.2)
                           + rng.gauss(0, 0.9))
        bank.append((episode, family, drifted, target, tuple(signals)))
    return bank


def _prob(signal: float, correction: float = 0.0) -> float:
    return _clip(_sigmoid(1.35 * signal + correction))


def _run_condition(seed: int, bank, condition: str) -> list[Trial]:
    history = {f: [] for f in range(4)}
    recent = {f: [] for f in range(4)}
    lead_errors = {f: [] for f in range(4)}
    team_errors = {f: [] for f in range(4)}
    rows = []
    for episode, family, drifted, target, signals in bank:
        raw = [_prob(x) for x in signals]
        correction_acc = mean(history[family][-20:]) if history[family] else 0.0
        correction_evo = mean(recent[family][-5:]) if recent[family] else 0.0

        if condition == "C0_individual":
            prediction, intervention, latency, cost, shared = raw[0], 0, 1.0, 1.0, None
        elif condition == "C1_accumulative_memory":
            prediction = _clip(raw[0] + correction_acc)
            intervention, latency, cost, shared = 0, 1.15, 1.1, None
        elif condition == "C2_evolutionary_memory":
            prediction = _clip(raw[0] + 0.65 * correction_evo)
            intervention, latency, cost, shared = 0, 1.25, 1.2, None
        elif condition == "C3_multi_no_admin":
            votes = [int(p >= 0.5) for p in raw]
            prediction = mean(raw)
            intervention, latency, cost = 0, 1.8, 2.4
            shared = int(all(v == votes[0] for v in votes) and votes[0] != target)
        elif condition == "C4_multi_meta_admin_pa":
            votes = [int(p >= 0.5) for p in raw]
            disagreement = len(set(votes)) > 1
            # PA is consultative: intervene only when disagreement is present.
            # Meta-observer uses the accumulated performance of the lead singular
            # versus the ensemble, estimated only from past episodes.
            intervention = int(disagreement)
            lead_history = lead_errors[family][-20:]
            team_history = team_errors[family][-20:]
            lead_loss = mean(lead_history) if lead_history else 0.25
            team_loss = mean(team_history) if team_history else 0.25
            use_team = disagreement and team_loss <= lead_loss
            prediction = mean(raw) if use_team else raw[0]
            latency = 2.0 + 0.35 * intervention
            cost = 2.8 + 0.5 * intervention
            shared = int(all(v == votes[0] for v in votes) and votes[0] != target)
        else:
            raise ValueError(f"unknown condition: {condition}")

        prediction = _clip(prediction)
        correct = int((prediction >= 0.5) == bool(target))
        # Calibration feedback: signed residual, stored after prediction.
        residual = target - prediction
        history[family].append(residual)
        recent[family].append(residual)
        lead_errors[family].append(abs(target - raw[0]))
        team_errors[family].append(abs(target - mean(raw)))
        rows.append(Trial(seed, episode, family, drifted, condition,
                          prediction, target, correct, intervention,
                          latency, cost, shared))
    return rows


def run_benchmark(seeds: int = 12, episodes: int = 120) -> dict:
    if (isinstance(seeds, bool) or not isinstance(seeds, int)
            or isinstance(episodes, bool) or not isinstance(episodes, int)
            or seeds < 2 or episodes < 20 or episodes % 4):
        raise ValueError("use >=2 seeds and >=20 episodes divisible by four")
    all_rows = []
    for seed in range(seeds):
        bank = _task_bank(seed, episodes)
        for condition in CONDITIONS:
            all_rows.extend(_run_condition(seed, bank, condition))

    summaries = {}
    for condition in CONDITIONS:
        rows = [r for r in all_rows if r.condition == condition]
        post = [r for r in rows if r.drifted]
        summaries[condition] = {
            "n": len(rows),
            "accuracy": mean(r.correct for r in rows),
            "brier": mean((r.prediction - r.target) ** 2 for r in rows),
            "post_drift_accuracy": mean(r.correct for r in post),
            "intervention_rate": mean(r.intervention for r in rows),
            "mean_latency_units": mean(r.latency_units for r in rows),
            "mean_cost_units": mean(r.cost_units for r in rows),
            "shared_error_rate": (
                mean(r.shared_error for r in rows if r.shared_error is not None)
                if any(r.shared_error is not None for r in rows) else None
            ),
        }

    paired = {}
    for condition in CONDITIONS[1:]:
        diffs = []
        for seed in range(seeds):
            base = [r for r in all_rows if r.seed == seed and r.condition == CONDITIONS[0]]
            test = [r for r in all_rows if r.seed == seed and r.condition == condition]
            diffs.append(mean(r.correct for r in test) - mean(r.correct for r in base))
        paired[condition] = {
            "mean_accuracy_delta_vs_C0": mean(diffs),
            "seed_level_deltas": diffs,
            "n_paired_seeds": seeds,
        }

    payload = {
        "protocol": "CEUNIA-OMEGA20-SINGULAR01-v1",
        "evidence_class": "SYNTHETIC_PROTOCOL_REHEARSAL",
        "seeds": seeds,
        "episodes_per_seed": episodes,
        "conditions": list(CONDITIONS),
        "metrics": summaries,
        "paired_seed_comparisons_vs_C0": paired,
        "limitations": [
            "Synthetic tasks and policies only; no human or production AI participants.",
            "Policy implementations are illustrative and not optimized equally.",
            "Seed-level deltas are descriptive; no causal or population claim.",
            "Transfer is not independently established by this protocol version.",
            "Shared-error rate is defined only for the two multi-singular conditions.",
            "No metric here measures subjective consciousness.",
        ],
        "trials": [asdict(r) for r in all_rows],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    payload["sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload


if __name__ == "__main__":
    report = run_benchmark()
    with open("/tmp/ceunia_omega20_singular01_report.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
    print(json.dumps({k: v for k, v in report.items() if k != "trials"},
                     indent=2, sort_keys=True))

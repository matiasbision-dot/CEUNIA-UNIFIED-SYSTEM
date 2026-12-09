"""CEUNIA Potercia v2 paired synthetic experiment.

This is an isolated experimental harness. It does not modify the v1.3
notebook or production decision paths.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

VERSION = "2.0.0-protocol"
SEEDS = tuple(range(32))
N = 720
WARMUP_START = 24
TRAIN_END = 360
VALIDATION_END = 520
OOS_START = VALIDATION_END
HISTORY_LIMIT = 32
RECENT_WINDOW = 8
POTERCIA_WEIGHT = 0.50
META_POTERCIA_WEIGHT = 0.20


def generate_series(seed: int, n: int = N) -> np.ndarray:
    """Same synthetic generator as the corrected Untitled130 v1.3 benchmark."""
    rng = np.random.default_rng(seed)
    y = np.zeros(n, dtype=float)
    for t in range(1, n):
        regime = 0.00 if t < 180 else 0.35 if t < 360 else -0.30 if t < 520 else 0.50
        drift = 0.0007 * t
        seasonal = 0.22 * math.sin(t / 13.0) + 0.12 * math.sin(t / 31.0)
        nonlinear = 0.08 * math.sin(y[t - 1] * 2.5)
        noise_scale = 0.035 + 0.025 * (1 + math.sin(t / 47.0))
        y[t] = (0.72 * y[t - 1] + seasonal + nonlinear + regime
                + drift + rng.normal(0, noise_scale))
    return y


def candidates(history: np.ndarray) -> list[float]:
    h = np.asarray(history, dtype=float)
    last = float(h[-1])
    w5 = float(np.mean(h[-5:]))
    w12 = float(np.mean(h[-12:]))
    w24 = float(np.mean(h[-24:]))
    ema = last
    for value in h[-24:]:
        ema = 0.25 * value + 0.75 * ema
    if len(h) >= 12:
        x = np.arange(12, dtype=float)
        yy = h[-12:]
        slope = float(np.polyfit(x, yy, 1)[0])
        trend = float(yy[-1] + slope)
    else:
        trend = last
    return [last, w5, w12, w24, ema, trend]


@dataclass
class CandidateState:
    errors: list[float] = field(default_factory=list)
    previous_potercia: float | None = None


@dataclass
class Decision:
    choice: int
    base_scores: list[float]
    potercia: list[float]
    meta_potercia: list[float]
    final_scores: list[float]


class PoterciaV2:
    """Candidate-specific Potercia and lagged MetaPotercia decision rule."""

    def __init__(self, use_potercia: bool, use_meta_potercia: bool):
        self.use_potercia = use_potercia
        self.use_meta_potercia = use_meta_potercia
        self.states = [CandidateState() for _ in range(6)]
        self.trace: list[dict[str, Any]] = []

    @staticmethod
    def _potercia(errors: list[float]) -> float:
        if not errors:
            return 0.5
        recent = errors[-RECENT_WINDOW:]
        recent_mae = float(np.mean(np.abs(recent)))
        performance = 1.0 / (1.0 + recent_mae)

        # Inertia is temporal stability: agreement between the recent and
        # preceding error windows. It is not a proxy for sample count.
        previous = errors[-2 * RECENT_WINDOW:-RECENT_WINDOW]
        if len(previous) < 2:
            inertia = 0.5
        else:
            previous_mae = float(np.mean(np.abs(previous)))
            relative_shift = abs(recent_mae - previous_mae) / (previous_mae + 1e-9)
            inertia = 1.0 / (1.0 + relative_shift)
        return 0.65 * performance + 0.35 * inertia

    @staticmethod
    def _center(values: list[float]) -> np.ndarray:
        arr = np.asarray(values, dtype=float)
        return arr - float(np.mean(arr))

    def decide(self) -> Decision:
        maes = [
            float(np.mean(np.abs(s.errors[-HISTORY_LIMIT:]))) if s.errors else float("inf")
            for s in self.states
        ]
        # Warm-up has enough observations before any scored decision.
        if any(not math.isfinite(x) for x in maes):
            raise RuntimeError("Decision requested before all candidates have history")

        base_scores = [-x for x in maes]
        pot = [self._potercia(s.errors) for s in self.states]
        meta = [
            0.0 if s.previous_potercia is None
            else max(-1.0, min(1.0, pot[i] - s.previous_potercia))
            for i, s in enumerate(self.states)
        ]

        scale = max(float(np.median(maes)), 1e-6)
        final = list(base_scores)
        if self.use_potercia:
            centered = self._center(pot)
            final = [v + POTERCIA_WEIGHT * scale * float(centered[i])
                     for i, v in enumerate(final)]
        if self.use_meta_potercia:
            centered_meta = self._center(meta)
            final = [v + META_POTERCIA_WEIGHT * scale * float(centered_meta[i])
                     for i, v in enumerate(final)]

        choice = int(np.argmax(final))
        return Decision(choice, base_scores, pot, meta, final)

    def reveal(self, prediction_values: list[float], target: float,
               decision: Decision, t: int, stage: str) -> None:
        # The current target is revealed only after the decision is fixed.
        for i, prediction in enumerate(prediction_values):
            state = self.states[i]
            state.errors.append(float(prediction - target))
            state.errors = state.errors[-HISTORY_LIMIT:]
            state.previous_potercia = decision.potercia[i]
        self.trace.append({
            "t": t,
            "stage": stage,
            "choice": decision.choice,
            "target_revealed_after_choice": True,
            "base_scores": decision.base_scores,
            "potercia": decision.potercia,
            "meta_potercia": decision.meta_potercia,
            "final_scores": decision.final_scores,
        })


def run_seed(seed: int, arm: str) -> dict[str, Any]:
    y = generate_series(seed)
    state = PoterciaV2(
        use_potercia=arm in {"Core+Potercia", "Core+Potercia+MetaPotercia"},
        use_meta_potercia=arm in {"Core+MetaPotercia", "Core+Potercia+MetaPotercia"},
    )

    # Initialize candidate-specific histories from training data.
    for t in range(WARMUP_START, TRAIN_END):
        preds = candidates(y[:t])
        # Use the Core rolling-MAE choice during initialization.
        if t == WARMUP_START:
            choice = 0
        else:
            maes = [np.mean(np.abs(s.errors[-HISTORY_LIMIT:])) for s in state.states]
            choice = int(np.argmin(maes))
        decision = state.decide() if t > WARMUP_START + 23 else None
        if decision is None:
            # Seed all candidate histories with causal predictions; no
            # adaptive choice is scored during the initial 24-point warm-up.
            for i, p in enumerate(preds):
                state.states[i].errors.append(float(p - y[t]))
                state.states[i].errors = state.states[i].errors[-HISTORY_LIMIT:]
                state.states[i].previous_potercia = state._potercia(state.states[i].errors)
        else:
            state.reveal(preds, float(y[t]), decision, t, "train")

    # Validation is a predeclared online adaptation period, not a tuning set.
    # Hyperparameters are fixed constants above; no validation search occurs.
    for t in range(TRAIN_END, VALIDATION_END):
        preds = candidates(y[:t])
        decision = state.decide()
        state.reveal(preds, float(y[t]), decision, t, "validation")

    # OOS: decision -> fixed prediction -> reveal target -> update histories.
    predictions, targets, choices = [], [], []
    for t in range(OOS_START, len(y)):
        preds = candidates(y[:t])
        decision = state.decide()
        prediction = float(preds[decision.choice])
        target = float(y[t])
        predictions.append(prediction)
        targets.append(target)
        choices.append(decision.choice)
        state.reveal(preds, target, decision, t, "oos")

    errors = np.asarray(predictions) - np.asarray(targets)
    return {
        "seed": seed,
        "arm": arm,
        "mae": float(np.mean(np.abs(errors))),
        "mse": float(np.mean(errors ** 2)),
        "choices": choices,
        "choice_switches": int(sum(a != b for a, b in zip(choices, choices[1:]))),
        "oos_n": len(targets),
        "trace_sha256": sha256_json(state.trace),
        "trace": state.trace,
    }


def run_baseline_seed(seed: int) -> dict[str, Any]:
    y = generate_series(seed)
    candidate_errors = [[] for _ in range(6)]
    for t in range(TRAIN_END, VALIDATION_END):
        preds = candidates(y[:t])
        for i, p in enumerate(preds):
            candidate_errors[i].append(float(p - y[t]))
    chosen = int(np.argmin([np.mean(np.abs(e)) for e in candidate_errors]))
    predictions = [candidates(y[:t])[chosen] for t in range(OOS_START, len(y))]
    targets = y[OOS_START:]
    errors = np.asarray(predictions) - targets
    return {
        "seed": seed, "arm": "Baseline", "mae": float(np.mean(np.abs(errors))),
        "mse": float(np.mean(errors ** 2)), "chosen_candidate": chosen,
        "choices": [chosen] * len(targets), "choice_switches": 0,
        "oos_n": len(targets), "trace_sha256": None,
    }


def sha256_json(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def ci95(values: list[float]) -> dict[str, float]:
    arr = np.asarray(values, dtype=float)
    mean = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1))
    half = 1.96 * sd / math.sqrt(len(arr))
    return {"mean": mean, "std": sd, "ci95_low": mean - half, "ci95_high": mean + half}


def run_experiment() -> dict[str, Any]:
    arms = [
        "Baseline", "Core", "Core+Potercia",
        "Core+MetaPotercia", "Core+Potercia+MetaPotercia",
    ]
    per_seed: dict[str, list[dict[str, Any]]] = {arm: [] for arm in arms}
    for seed in SEEDS:
        per_seed["Baseline"].append(run_baseline_seed(seed))
        for arm in arms[1:]:
            per_seed[arm].append(run_seed(seed, arm))

    results = {}
    for arm, records in per_seed.items():
        results[arm] = {
            "mae": ci95([r["mae"] for r in records]),
            "mse": ci95([r["mse"] for r in records]),
            "seeds": len(records),
            "mean_choice_switches": float(np.mean([r["choice_switches"] for r in records])),
        }

    paired = {}
    comparator = per_seed["Core"]
    for arm in arms:
        if arm == "Core":
            continue
        diffs = [a["mae"] - b["mae"] for a, b in zip(per_seed[arm], comparator)]
        paired[arm + "_minus_Core_MAE"] = {
            **ci95(diffs),
            "interpretation": "negative favors the named arm; positive favors Core",
            "per_seed": diffs,
        }

    # Mechanism checks: enabled signals must alter final scores for at least
    # one OOS decision over the full paired seed set.
    mechanism = {}
    for arm in arms[1:]:
        rows = [r for r in per_seed[arm] if r.get("trace")]
        oos_events = [
            event for row in rows for event in row["trace"]
            if event["stage"] == "oos"
        ]
        mechanism[arm] = {
            "has_oos_trace": bool(rows),
            "decision_trace_hashes": [r["trace_sha256"] for r in rows],
            "oos_decisions_with_score_change_vs_core": sum(
                any(abs(a - b) > 1e-12
                    for a, b in zip(event["base_scores"], event["final_scores"]))
                for event in oos_events
            ),
            "oos_decisions_with_candidate_change_vs_core_rule": sum(
                event["choice"] != int(np.argmax(event["base_scores"]))
                for event in oos_events
            ),
        }

    report = {
        "protocol": {
            "version": VERSION, "seeds": list(SEEDS), "n": N,
            "warmup_start": WARMUP_START, "train_end": TRAIN_END,
            "validation_end": VALIDATION_END, "oos_start": OOS_START,
            "oos_only_metric": True, "future_leakage": False,
            "hyperparameters_frozen": True,
            "primary_metric": "per-seed OOS MAE",
            "ci_method": "normal 95% CI across 32 paired seed-level values (1.96*SE)",
            "weights": {"potercia": POTERCIA_WEIGHT, "meta_potercia": META_POTERCIA_WEIGHT},
        },
        "results": results,
        "paired_differences": paired,
        "mechanism_checks": mechanism,
        "per_seed": {
            arm: [{k: v for k, v in row.items() if k != "trace"} for row in rows]
            for arm, rows in per_seed.items()
        },
        "limitations": [
            "Synthetic data only; no real-world predictive claim.",
            "Validation is an online adaptation period, not a hyperparameter tuning set.",
            "Potercia v2 uses candidate-specific recent error performance and temporal stability.",
            "MetaPotercia v2 is a lagged first difference of candidate-specific Potercia, not a claim of subjective meta-awareness.",
            "The 24-observation initial warm-up seeds histories before scored train decisions.",
            "The CI is a normal approximation over seed-level paired differences; small effects require cautious interpretation.",
        ],
    }
    report["result_sha256"] = sha256_json(report)
    return report


if __name__ == "__main__":
    result = run_experiment()
    output = Path("/tmp/ceunia_potercia_v2_report.json")
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"results": result["results"],
                      "paired_differences": {
                          k: {m: v[m] for m in ("mean", "ci95_low", "ci95_high")}
                          for k, v in result["paired_differences"].items()
                      },
                      "result_sha256": result["result_sha256"]}, indent=2))

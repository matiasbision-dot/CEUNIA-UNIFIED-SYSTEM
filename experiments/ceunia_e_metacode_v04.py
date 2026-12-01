"""CEUNIA-E PACR v0.4: reproducible synthetic observatory with drift ablations.

This is a controlled synthetic benchmark, not evidence of real-world superiority.
Predictions are committed before labels are revealed. Drift decisions use completed,
non-overlapping windows and a predeclared threshold.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from dataclasses import dataclass
from typing import Any

VERSION = "CEUNIA-E-PACR-0.4"
WINDOW = 50
DRIFT_THRESHOLD = 0.035
COOLDOWN_STEPS = 150
BOOST_STEPS = 80
BOOST_FACTOR = 1.8
T_CRITICAL_95 = {3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447,
                 8: 2.365, 9: 2.306, 10: 2.262, 20: 2.093}


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def log_loss(probability: float, label: int) -> float:
    p = min(1.0 - 1e-12, max(1e-12, probability))
    return -(label * math.log(p) + (1 - label) * math.log(1 - p))


@dataclass
class Expert:
    learning_rate: float
    weight: float = 0.0
    bias: float = 0.0

    def predict(self, x: float) -> float:
        z = max(-30.0, min(30.0, self.weight * x + self.bias))
        return 1.0 / (1.0 + math.exp(-z))

    def update(self, x: float, y: int, scale: float = 1.0) -> None:
        error = self.predict(x) - y
        self.weight -= self.learning_rate * scale * error * x
        self.bias -= self.learning_rate * scale * error


class CompletedWindowDriftDetector:
    """Trigger only after two consecutive, completed, non-overlapping bad windows."""

    def __init__(self, window: int = WINDOW, threshold: float = DRIFT_THRESHOLD):
        if window < 2 or not math.isfinite(threshold) or threshold <= 0:
            raise ValueError("window must be >= 2 and threshold must be finite and positive")
        self.window = window
        self.threshold = threshold
        self.pending: list[float] = []
        self.reference: float | None = None
        self.consecutive_bad_windows = 0
        self.completed_windows = 0

    def observe(self, loss: float) -> bool:
        if not math.isfinite(loss) or loss < 0:
            raise ValueError("loss must be finite and non-negative")
        self.pending.append(loss)
        if len(self.pending) < self.window:
            return False
        current = statistics.mean(self.pending)
        self.pending.clear()
        self.completed_windows += 1
        if self.reference is None:
            self.reference = current
            return False
        if current > self.reference + self.threshold:
            self.consecutive_bad_windows += 1
        else:
            self.consecutive_bad_windows = 0
        if self.consecutive_bad_windows >= 2:
            self.reference = current
            self.consecutive_bad_windows = 0
            return True
        return False


class EventLedger:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def append(self, kind: str, payload: dict[str, Any]) -> None:
        event = {
            "seq": len(self.events) + 1,
            "type": kind,
            "payload": payload,
            "prev_hash": self.events[-1]["hash"] if self.events else "GENESIS",
        }
        event["hash"] = canonical_hash(event)
        self.events.append(event)

    def verify(self) -> bool:
        previous = "GENESIS"
        for event in self.events:
            core = dict(event)
            digest = core.pop("hash", None)
            if core.get("prev_hash") != previous or canonical_hash(core) != digest:
                return False
            previous = digest
        return True


class OnlineLogistic:
    def __init__(self, learning_rate: float = 0.05):
        self.expert = Expert(learning_rate)
        self.ledger = EventLedger()

    def step(self, x: float, y: int, t: int) -> float:
        p = self.expert.predict(x)
        loss = log_loss(p, y)
        self.ledger.append("prediction_committed", {"t": t, "x": round(x, 10), "p": round(p, 10)})
        self.ledger.append("label_revealed", {"t": t, "label": y, "loss": round(loss, 10)})
        self.expert.update(x, y)
        self.ledger.append("learning_update", {"t": t, "model": "single_online_logistic"})
        return loss


class AdaptiveEnsemble:
    def __init__(self, drift_aware: bool = False, *, reset_weights: bool = True, boost_learning: bool = True):
        self.experts = [Expert(0.015), Expert(0.05), Expert(0.14)]
        self.log_weights = [0.0, 0.0, 0.0]
        self.ledger = EventLedger()
        self.drift_aware = drift_aware
        self.detector = CompletedWindowDriftDetector()
        self.reset_weights = reset_weights
        self.boost_learning = boost_learning
        self.boost_remaining = 0
        self.cooldown_remaining = 0
        self.drift_events = 0

    def predict(self, x: float) -> tuple[float, list[float]]:
        predictions = [expert.predict(x) for expert in self.experts]
        weights = [math.exp(max(-20.0, min(20.0, value))) for value in self.log_weights]
        combined = sum(p * w for p, w in zip(predictions, weights)) / sum(weights)
        return min(1.0 - 1e-9, max(1e-9, combined)), predictions

    def step(self, x: float, y: int, t: int) -> float:
        p, expert_predictions = self.predict(x)
        loss = log_loss(p, y)
        self.ledger.append("prediction_committed", {"t": t, "x": round(x, 10), "p": round(p, 10)})

        self.ledger.append("label_revealed", {"t": t, "label": y, "loss": round(loss, 10)})
        trigger = False
        if self.drift_aware:
            if self.cooldown_remaining > 0:
                self.cooldown_remaining -= 1
            elif self.detector.observe(loss):
                trigger = True
                self.drift_events += 1
                if self.reset_weights:
                    self.log_weights = [0.0, 0.0, 0.0]
                if self.boost_learning:
                    self.boost_remaining = BOOST_STEPS
                self.cooldown_remaining = COOLDOWN_STEPS
                self.ledger.append("drift_detected", {
                    "t": t, "window": WINDOW, "threshold": DRIFT_THRESHOLD,
                    "reset_weights": self.reset_weights, "boost_learning": self.boost_learning,
                })

        scale = BOOST_FACTOR if self.boost_learning and self.boost_remaining > 0 else 1.0
        for expert in self.experts:
            expert.update(x, y, scale)
        for i, q in enumerate(expert_predictions):
            self.log_weights[i] = max(-20.0, min(20.0, self.log_weights[i] - 0.12 * log_loss(q, y)))
        if self.boost_remaining > 0:
            self.boost_remaining -= 1
        self.ledger.append("learning_update", {
            "t": t, "drift_trigger": trigger, "boost_remaining": self.boost_remaining,
        })
        return loss


def make_stream(n: int, seed: int, *, reversal: bool = True) -> list[tuple[float, int]]:
    if n < 4:
        raise ValueError("n must be >= 4")
    rng = random.Random(seed)
    switch_at = n // 2 if reversal else n + 1
    rows = []
    for t in range(n):
        x = rng.uniform(-1.0, 1.0)
        sign = 1.0 if t < switch_at else -1.0
        probability = 1.0 / (1.0 + math.exp(-5.0 * sign * x))
        rows.append((x, int(rng.random() < probability)))
    return rows


def _mean_ci(values: list[float]) -> dict[str, float]:
    mean = statistics.mean(values)
    sd = statistics.stdev(values) if len(values) > 1 else 0.0
    critical = T_CRITICAL_95.get(len(values), 1.96)
    half_width = critical * sd / math.sqrt(len(values)) if values else 0.0
    return {"mean": mean, "sd": sd, "ci95_low": mean - half_width, "ci95_high": mean + half_width}


def run_one(seed: int, n: int = 3000) -> dict[str, Any]:
    stream = make_stream(n, seed)
    models = {
        "single_online_logistic": OnlineLogistic(),
        "adaptive_ensemble": AdaptiveEnsemble(),
        "drift_aware_full": AdaptiveEnsemble(True, reset_weights=True, boost_learning=True),
        "drift_without_weight_reset": AdaptiveEnsemble(True, reset_weights=False, boost_learning=True),
        "drift_without_learning_boost": AdaptiveEnsemble(True, reset_weights=True, boost_learning=False),
    }
    output: dict[str, Any] = {}
    half = n // 2
    for name, model in models.items():
        losses = [model.step(x, y, t) for t, (x, y) in enumerate(stream)]
        ledger = model.ledger
        output[name] = {
            "mean_log_loss": statistics.mean(losses),
            "first_half_log_loss": statistics.mean(losses[:half]),
            "second_half_log_loss": statistics.mean(losses[half:]),
            "post_switch_100_log_loss": statistics.mean(losses[half:half + min(100, n - half)]),
            "drift_events": getattr(model, "drift_events", 0),
            "hash_chain_valid": ledger.verify(),
            "events": len(ledger.events),
        }
    return {"seed": seed, "n": n, "models": output}


def run_suite(seed_start: int = 20261018, seeds: int = 20, n: int = 3000) -> dict[str, Any]:
    if seeds < 2:
        raise ValueError("seeds must be >= 2 to estimate uncertainty")
    results = [run_one(seed_start + i, n) for i in range(seeds)]
    names = list(results[0]["models"])
    summary: dict[str, Any] = {}
    for name in names:
        summary[name] = {}
        for metric in ("mean_log_loss", "first_half_log_loss", "second_half_log_loss", "post_switch_100_log_loss"):
            summary[name][metric] = _mean_ci([row["models"][name][metric] for row in results])
        summary[name]["drift_events_mean"] = statistics.mean(row["models"][name]["drift_events"] for row in results)
        summary[name]["all_hash_chains_valid"] = all(row["models"][name]["hash_chain_valid"] for row in results)

    baseline = [row["models"]["single_online_logistic"]["mean_log_loss"] for row in results]
    for name in names[1:]:
        gains = [b - row["models"][name]["mean_log_loss"] for b, row in zip(baseline, results)]
        summary[name]["paired_gain_vs_single"] = _mean_ci(gains)
        summary[name]["seeds_better_than_single"] = sum(value > 0 for value in gains)

    content = {
        "version": VERSION, "dataset": "synthetic_nonstationary_stream",
        "seed_start": seed_start, "seeds": seeds, "observations_per_seed": n,
        "total_observations": seeds * n, "concept_reversal_at_halfway": True,
        "drift_detector": {
            "window_type": "non_overlapping_completed_windows", "window_size": WINDOW,
            "reference": "first completed window", "threshold_log_loss_delta": DRIFT_THRESHOLD,
            "consecutive_bad_windows_required": 2, "cooldown_steps": COOLDOWN_STEPS,
            "learning_rate_boost_factor": BOOST_FACTOR, "boost_steps": BOOST_STEPS,
        },
        "models": summary,
        "all_hash_chains_valid": all(summary[name]["all_hash_chains_valid"] for name in names),
        "metrics_status": "synthetic-only; Potercia and Metapotercia not evaluated as validated universal metrics",
        "real_world_predictive_claim": False,
        "limitations": [
            "Synthetic data only; concept reversal is deliberately preconstructed.",
            "Threshold is predeclared for this benchmark, not selected on an independent real-world holdout.",
            "Confidence intervals quantify variation across fixed-seed synthetic runs, not external validity.",
            "Ablations isolate reset and boost effects only; further ablations remain necessary.",
            "Hash chains detect changes in recorded events but do not authenticate source data.",
        ],
    }
    report = {**content, "raw_seed_results": results}
    report["report_sha256"] = canonical_hash(report)
    return report


if __name__ == "__main__":
    from pathlib import Path

    report = run_suite()
    report_path = Path("/tmp/ceunia_e_pacr_v04_synthetic_report.json")
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = {
        "version": report["version"],
        "seeds": report["seeds"],
        "observations_per_seed": report["observations_per_seed"],
        "total_observations": report["total_observations"],
        "models": report["models"],
        "all_hash_chains_valid": report["all_hash_chains_valid"],
        "real_world_predictive_claim": report["real_world_predictive_claim"],
        "report_sha256": report["report_sha256"],
        "artifact_path": str(report_path),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))

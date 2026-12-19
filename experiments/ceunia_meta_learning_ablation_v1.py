"""CEUNIA meta-learning ablation v1: controlled synthetic experiments.

Separates PACR drift-response mechanisms and tests whether OMEGA10's
environmental signal adds information beyond the human+AI proxy.
Synthetic-only; no human, production, consciousness or causal claims.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

from experiments.ceunia_e_metacode_v04 import AdaptiveEnsemble, make_stream

SEEDS = 20
N = 3000
OMEGA_TASKS = 500
RECOVERY_WINDOW = 100
RECOVERY_LOG_LOSS_LIMIT = 0.65


def ci(values: list[float]) -> dict[str, float]:
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if len(values) > 1 else 0.0
    # t critical for 19 df; conservative fixed value for the preregistered 20 seeds.
    half = 2.093 * sd / math.sqrt(len(values)) if len(values) > 1 else 0.0
    return {"mean": mean, "sd": sd, "ci95_low": mean-half, "ci95_high": mean+half}


def make_gradual_stream(n: int, seed: int, ramp: int = 300) -> list[tuple[float, int]]:
    rng = random.Random(seed)
    switch = n // 2
    rows = []
    for t in range(n):
        x = rng.uniform(-1.0, 1.0)
        if t < switch:
            coefficient = 5.0
        else:
            progress = min(1.0, (t-switch)/max(1, ramp))
            coefficient = 5.0 - 10.0*progress
        probability = 1.0/(1.0+math.exp(-coefficient*x))
        rows.append((x, int(rng.random() < probability)))
    return rows


def run_pacr_stream(stream: list[tuple[float, int]], switch: int | None) -> dict[str, Any]:
    arms = {
        "ensemble_no_drift": AdaptiveEnsemble(False),
        "drift_no_reset_no_boost": AdaptiveEnsemble(True, reset_weights=False, boost_learning=False),
        "drift_reset_only": AdaptiveEnsemble(True, reset_weights=True, boost_learning=False),
        "drift_boost_only": AdaptiveEnsemble(True, reset_weights=False, boost_learning=True),
        "drift_full": AdaptiveEnsemble(True, reset_weights=True, boost_learning=True),
    }
    result = {}
    for name, model in arms.items():
        losses = [model.step(x, y, t) for t, (x, y) in enumerate(stream)]
        detections = [
            event["payload"]["t"] for event in model.ledger.events
            if event["type"] == "drift_detected"
        ]
        recovery = None
        if switch is not None:
            for end in range(switch + RECOVERY_WINDOW, len(losses)+1):
                window = losses[end-RECOVERY_WINDOW:end]
                if statistics.fmean(window) <= RECOVERY_LOG_LOSS_LIMIT:
                    recovery = end - switch
                    break
        result[name] = {
            "mean_log_loss": statistics.fmean(losses),
            "first_half_log_loss": statistics.fmean(losses[:len(losses)//2]),
            "second_half_log_loss": statistics.fmean(losses[len(losses)//2:]),
            "post_switch_100_log_loss": (
                statistics.fmean(losses[switch:switch+100]) if switch is not None else None
            ),
            "drift_events": len(detections),
            "detection_delay": (detections[0]-switch if detections and switch is not None else None),
            "recovery_delay": recovery,
            "hash_chain_valid": model.ledger.verify(),
        }
    return result


def run_pacr() -> dict[str, Any]:
    abrupt, gradual, stationary = [], [], []
    for i in range(SEEDS):
        seed = 20261218+i
        abrupt.append(run_pacr_stream(make_stream(N, seed, reversal=True), N//2))
        gradual.append(run_pacr_stream(make_gradual_stream(N, seed), N//2))
        stationary.append(run_pacr_stream(make_stream(N, seed, reversal=False), None))

    names = list(abrupt[0])
    summary = {}
    for name in names:
        row = {}
        for metric in ("mean_log_loss", "second_half_log_loss", "post_switch_100_log_loss",
                       "detection_delay", "recovery_delay", "drift_events"):
            values = [run[name][metric] for run in abrupt if run[name][metric] is not None]
            row[metric] = ci(values) if values else None
        row["abrupt_hash_chains_valid"] = all(run[name]["hash_chain_valid"] for run in abrupt)
        row["gradual_mean_log_loss"] = ci([run[name]["mean_log_loss"] for run in gradual])
        row["gradual_drift_events_mean"] = statistics.fmean(run[name]["drift_events"] for run in gradual)
        row["stationary_false_alarm_rate"] = statistics.fmean(
            1.0 if run[name]["drift_events"] else 0.0 for run in stationary
        )
        summary[name] = row

    baseline = [run["ensemble_no_drift"]["mean_log_loss"] for run in abrupt]
    paired = {}
    for name in names:
        if name == "ensemble_no_drift":
            continue
        gains = [b-run[name]["mean_log_loss"] for b, run in zip(baseline, abrupt)]
        paired[name] = {**ci(gains), "wins": sum(x > 0 for x in gains), "n": SEEDS}
    return {
        "seeds": SEEDS, "observations_per_seed": N, "total_abrupt_observations": SEEDS*N,
        "arms": summary, "paired_gain_vs_ensemble_no_drift": paired,
        "preregistered_recovery_rule": {
            "window": RECOVERY_WINDOW, "mean_log_loss_at_most": RECOVERY_LOG_LOSS_LIMIT,
            "description": "first post-switch rolling window meeting fixed loss threshold"
        },
        "limitations": [
            "Synthetic-only streams with scripted abrupt, gradual or absent drift.",
            "Recovery threshold is benchmark-specific and must not be transferred to real data.",
            "Detection and recovery are descriptive; fixed-seed confidence intervals do not establish external validity.",
            "A hash-chain pass verifies recorded-event integrity, not source truth."
        ]
    }


def sigmoid(v: float) -> float:
    return 1.0/(1.0+math.exp(-max(-30.0, min(30.0, v))))


def clip(p: float) -> float:
    return min(1.0-1e-12, max(1e-12, p))


def metrics(pred: list[float], labels: list[int]) -> dict[str, float]:
    losses = [-(y*math.log(clip(p))+(1-y)*math.log(1-clip(p))) for p,y in zip(pred,labels)]
    return {
        "mean_log_loss": statistics.fmean(losses),
        "brier_score": statistics.fmean((p-y)**2 for p,y in zip(pred,labels)),
        "accuracy": statistics.fmean(int((p >= 0.5) == bool(y)) for p,y in zip(pred,labels)),
    }


def run_omega() -> dict[str, Any]:
    arms = ["human_ai", "human_ai_environment", "environment_shuffled", "environment_noise"]
    per_seed = {name: [] for name in arms}
    for seed in range(SEEDS):
        rng = random.Random(20261218+seed)
        labels, human, ai, env, env_noise = [], [], [], [], []
        for _ in range(OMEGA_TASKS):
            x, z = rng.gauss(0,1), rng.gauss(0,1)
            y = int(rng.random() < sigmoid(1.2*x+0.8*z))
            hp = sigmoid(0.75*x+rng.gauss(0,1.0))
            ap = sigmoid(1.05*x+rng.gauss(0,0.55))
            ep = sigmoid(1.05*x+0.8*z+rng.gauss(0,0.45))
            en = sigmoid(1.05*x+0.8*rng.gauss(0,1.0)+rng.gauss(0,0.45))
            labels.append(y); human.append(hp); ai.append(ap); env.append(ep); env_noise.append(en)
        shuffled = env[:]
        rng.shuffle(shuffled)
        predictions = {
            "human_ai": [0.5*h+0.5*a for h,a in zip(human,ai)],
            "human_ai_environment": [0.25*h+0.25*a+0.5*e for h,a,e in zip(human,ai,env)],
            "environment_shuffled": [0.25*h+0.25*a+0.5*e for h,a,e in zip(human,ai,shuffled)],
            "environment_noise": [0.25*h+0.25*a+0.5*e for h,a,e in zip(human,ai,env_noise)],
        }
        for name in arms:
            per_seed[name].append(metrics(predictions[name],labels))

    summary = {}
    for name in arms:
        summary[name] = {
            metric: ci([row[metric] for row in per_seed[name]])
            for metric in ("mean_log_loss","brier_score","accuracy")
        }
    baseline = [row["mean_log_loss"] for row in per_seed["human_ai"]]
    paired = {}
    for name in arms:
        if name == "human_ai":
            continue
        gains = [b-row["mean_log_loss"] for b,row in zip(baseline,per_seed[name])]
        paired[name] = {**ci(gains), "wins": sum(x>0 for x in gains), "n": SEEDS,
                        "interpretation": "positive means lower log-loss than human+AI"}
    return {
        "seeds": SEEDS, "tasks_per_seed": OMEGA_TASKS, "total_tasks_per_arm": SEEDS*OMEGA_TASKS,
        "arms": summary, "paired_gain_vs_human_ai": paired,
        "signal_definition": "environment score contains z, which is explicitly embedded in label generator",
        "limitations": [
            "Synthetic-only agents, tasks and environment signal.",
            "The generator embeds the z signal by construction; this tests incremental signal value, not discovery.",
            "Shuffling preserves the environment-score marginal distribution but breaks task alignment.",
            "No claims about human collaboration, ecological value, causal effects or consciousness."
        ]
    }


def main() -> None:
    report = {
        "protocol": "CEUNIA-META-LEARNING-ABLATION-1.0",
        "evidence_class": "SYNTHETIC_ONLY",
        "pacr": run_pacr(),
        "omega10": run_omega(),
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",",":"), allow_nan=False)
    report["report_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    path = Path("/tmp/ceunia_meta_learning_ablation_v1.json")
    path.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps({
        "protocol": report["protocol"], "evidence_class": report["evidence_class"],
        "pacr": report["pacr"], "omega10": report["omega10"],
        "report_sha256": report["report_sha256"], "artifact": str(path)
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

"""Cross-generator and transfer benchmark for CEUNIA MetaPotercia v2.

Synthetic-only, deterministic, causal evaluation. No production integration.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from typing import Callable

import numpy as np

N = 720
WARMUP = 24
TRAIN_END = 360
VALIDATION_END = 520
OOS_START = 520
HISTORY = 32
WINDOW = 8
POT_W = 0.50
META_W = 0.20
ARMS = ("Baseline", "Core", "Core+Potercia", "Core+MetaPotercia",
        "Core+Potercia+MetaPotercia")
FAMILIES = ("smooth", "abrupt", "nonstationary", "delayed_coupling")
DEVELOPMENT_SEEDS = tuple(range(1000, 1016))
CONFIRMATORY_SEEDS = tuple(range(2000, 2100))


def generate_series(family: str, seed: int, n: int = N) -> np.ndarray:
    """Generate one deterministic series from a named, distinct process."""
    if family not in FAMILIES:
        raise ValueError(f"unknown family: {family}")
    rng = np.random.default_rng(seed)
    y = np.zeros(n, dtype=float)
    x = 0.0
    latent = 0.0
    for t in range(1, n):
        if family == "smooth":
            drift = 0.0008 * t
            seasonal = 0.30 * math.sin(t / 19.0) + 0.10 * math.sin(t / 43.0)
            x = 0.82 * x + 0.18 * (seasonal + drift) + rng.normal(0, 0.025)
            y[t] = 0.78 * y[t-1] + x + rng.normal(0, 0.045)
        elif family == "abrupt":
            regime = 0.65 if (t // 90) % 2 else -0.45
            scale = 0.035 if (t // 120) % 2 else 0.11
            shock = rng.normal(0, 0.22) if rng.random() < 0.025 else 0.0
            y[t] = 0.62 * y[t-1] + regime + 0.12 * math.sin(t / 11) + rng.normal(0, scale) + shock
        elif family == "nonstationary":
            latent = 0.88 * latent + rng.normal(0, 0.08)
            scale = 0.025 + 0.00010 * t + 0.025 * (1 + math.sin(t / 37))
            interaction = 0.16 * math.tanh(y[t-1] * latent)
            y[t] = 0.55 * y[t-1] + 0.24 * math.sin(t / 17) + interaction + rng.normal(0, scale)
        else:  # Delayed-coupling structural holdout.
            delayed = y[max(0, t-9)]
            gate = 0.65 if (t // 140) % 2 else -0.35
            x = 0.90 * x + 0.10 * (gate + 0.18 * math.sin(t / 23)) + rng.normal(0, 0.02)
            y[t] = 0.48 * y[t-1] + 0.34 * delayed + x + rng.normal(0, 0.055)
    return y


def candidate_predictions(history: np.ndarray) -> list[float]:
    h = np.asarray(history, dtype=float)
    last = float(h[-1])
    means = [float(np.mean(h[-k:])) for k in (4, 8, 16)]
    ema = last
    for v in h[-24:]:
        ema = 0.22 * float(v) + 0.78 * ema
    if len(h) >= 12:
        xx = np.arange(12, dtype=float)
        slope = float(np.polyfit(xx, h[-12:], 1)[0])
        trend = float(h[-1] + slope)
    else:
        trend = last
    seasonal = float(h[-1] + 0.35 * (h[-1] - h[-min(13, len(h))]))
    return [last, *means, ema, trend, seasonal]


@dataclass
class CandidateHistory:
    errors: list[float]
    previous_pot: float | None = None


def potercia(errors: list[float]) -> float:
    if not errors:
        return 0.5
    recent = errors[-WINDOW:]
    performance = 1.0 / (1.0 + float(np.mean(np.abs(recent))))
    prior = errors[-2*WINDOW:-WINDOW]
    if len(prior) < 2:
        inertia = 0.5
    else:
        a = float(np.mean(np.abs(prior)))
        b = float(np.mean(np.abs(recent)))
        inertia = 1.0 / (1.0 + abs(b-a)/(a+1e-9))
    return 0.65 * performance + 0.35 * inertia


def run_seed(family: str, seed: int, arm: str) -> dict:
    y = generate_series(family, seed)
    histories = [CandidateHistory([]) for _ in range(7)]
    # Seed histories with strictly causal predictions over the warm-up.
    for t in range(1, WARMUP + 1):
        preds = candidate_predictions(y[:t])
        target = float(y[t])
        for i, p in enumerate(preds):
            histories[i].errors.append(float(p-target))
            histories[i].previous_pot = potercia(histories[i].errors)

    preds_oos, targets, choices = [], [], []
    trace_score_changes = 0
    trace_choice_changes = 0
    for t in range(WARMUP + 1, N):
        preds = candidate_predictions(y[:t])
        maes = [float(np.mean(np.abs(h.errors[-HISTORY:]))) for h in histories]
        base_scores = [-v for v in maes]
        pots = [potercia(h.errors) for h in histories]
        metas = [0.0 if h.previous_pot is None else
                 float(np.clip(pots[i]-h.previous_pot, -1.0, 1.0))
                 for i, h in enumerate(histories)]
        scores = np.asarray(base_scores, dtype=float)
        scale = max(float(np.median(maes)), 1e-6)
        use_pot = arm in ("Core+Potercia", "Core+Potercia+MetaPotercia")
        use_meta = arm in ("Core+MetaPotercia", "Core+Potercia+MetaPotercia")
        if use_pot:
            p = np.asarray(pots); scores = scores + POT_W * scale * (p-p.mean())
        if use_meta:
            m = np.asarray(metas); scores = scores + META_W * scale * (m-m.mean())
        choice = 0 if arm == "Baseline" else int(np.argmax(scores))
        if t >= OOS_START:
            trace_score_changes += int(np.any(np.abs(scores-np.asarray(base_scores)) > 1e-12))
            trace_choice_changes += int(choice != int(np.argmax(base_scores)))
            preds_oos.append(float(preds[choice]))
            targets.append(float(y[t]))
            choices.append(choice)
        # Prediction/choice is frozen above. Reveal target and then update.
        target = float(y[t])
        for i, p in enumerate(preds):
            histories[i].errors.append(float(p-target))
            histories[i].errors = histories[i].errors[-HISTORY:]
            histories[i].previous_pot = pots[i]

    errors = np.asarray(preds_oos) - np.asarray(targets)
    return {
        "family": family, "seed": seed, "arm": arm,
        "mae": float(np.mean(np.abs(errors))),
        "mse": float(np.mean(errors**2)),
        "choice_switches": int(sum(a != b for a,b in zip(choices, choices[1:]))),
        "score_change_decisions": trace_score_changes,
        "candidate_change_decisions": trace_choice_changes,
        "n_oos": len(targets),
    }


def mean_ci(values: list[float]) -> dict:
    a = np.asarray(values, dtype=float)
    mean = float(a.mean())
    se = float(a.std(ddof=1) / math.sqrt(len(a)))
    return {"mean": mean, "ci95_low": mean-1.96*se, "ci95_high": mean+1.96*se}


def summarize(records: list[dict]) -> dict:
    by = {(r["family"], r["seed"], r["arm"]): r for r in records}
    summary = {}
    for family in FAMILIES:
        family_summary = {}
        for arm in ARMS:
            rs = [r for r in records if r["family"] == family and r["arm"] == arm]
            family_summary[arm] = {"mae": mean_ci([r["mae"] for r in rs]),
                                   "mse": mean_ci([r["mse"] for r in rs]),
                                   "n": len(rs)}
        core = {r["seed"]: r for r in records if r["family"] == family and r["arm"] == "Core"}
        meta = {r["seed"]: r for r in records if r["family"] == family and r["arm"] == "Core+MetaPotercia"}
        diffs = [meta[s]["mae"]-core[s]["mae"] for s in sorted(core)]
        wins = sum(d < 0 for d in diffs)
        family_summary["primary_paired_meta_minus_core"] = {
            **mean_ci(diffs), "wins": wins, "losses": sum(d > 0 for d in diffs),
            "ties": sum(d == 0 for d in diffs),
            "relative_mae_change_pct": 100.0 * float(np.mean(diffs)) /
                max(float(np.mean([core[s]["mae"] for s in core])), 1e-12)
        }
        summary[family] = family_summary
    return summary


def run_benchmark(seeds: tuple[int, ...] = CONFIRMATORY_SEEDS) -> dict:
    records = []
    for family_index, family in enumerate(FAMILIES):
        for seed in seeds:
            # Disjoint deterministic RNG namespace per family. The report
            # preserves the logical seed and records the actual RNG seed.
            rng_seed = seed + family_index * 1_000_000
            for arm in ARMS:
                row = run_seed(family, rng_seed, arm)
                row["logical_seed"] = seed
                row["rng_seed"] = rng_seed
                records.append(row)
    summary = summarize(records)
    # Primary family-wise pooled contrast: all three development families.
    dev_diffs = []
    transfer_diffs = []
    lookup = {(r["family"], r["logical_seed"], r["arm"]): r for r in records}
    for family in FAMILIES[:3]:
        for seed in seeds:
            dev_diffs.append(lookup[(family,seed,"Core+MetaPotercia")]["mae"] -
                             lookup[(family,seed,"Core")]["mae"])
    for seed in seeds:
        transfer_diffs.append(lookup[(FAMILIES[3],seed,"Core+MetaPotercia")]["mae"] -
                              lookup[(FAMILIES[3],seed,"Core")]["mae"])
    report = {
        "protocol": {
            "version": "cross-generator-v1",
            "families": list(FAMILIES),
            "development_seeds": list(DEVELOPMENT_SEEDS),
            "confirmatory_seeds": list(seeds),
            "family_rng_seed_offsets": {family: i * 1_000_000 for i, family in enumerate(FAMILIES)},
            "n": N, "warmup": WARMUP, "train_end": TRAIN_END,
            "validation_end": VALIDATION_END, "oos_start": OOS_START,
            "arms": list(ARMS),
            "primary_contrast": "Core+MetaPotercia minus Core; negative favors MetaPotercia",
            "synthetic_only": True,
            "transfer_family_is_evaluation_only": True,
            "hyperparameters_frozen": True,
            "causal_order": "predict and freeze decision before target reveal and state update",
            "potercia_weight": POT_W, "meta_potercia_weight": META_W,
        },
        "per_family": summary,
        "development_pooled_primary": mean_ci(dev_diffs),
        "transfer_primary": mean_ci(transfer_diffs),
        "mechanism": {
            arm: {
                "score_change_decisions": sum(r["score_change_decisions"] for r in records if r["arm"] == arm),
                "candidate_change_decisions": sum(r["candidate_change_decisions"] for r in records if r["arm"] == arm),
            } for arm in ARMS
        },
        "records": records,
        "limitations": [
            "All observations are synthetic; no real-world efficacy is established.",
            "The transfer family is synthetic structural holdout, not external-world validation.",
            "Confidence intervals use a normal approximation over paired seed-level differences.",
            "The development and transfer generator equations are engineering test cases, not claims about universal data distributions."
        ],
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    report["report_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


if __name__ == "__main__":
    result = run_benchmark()
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, indent=2, sort_keys=True))

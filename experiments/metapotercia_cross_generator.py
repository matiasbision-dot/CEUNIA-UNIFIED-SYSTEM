"""Cross-generator and transfer benchmark for CEUNIA MetaPotercia v2.

Pure-Python, synthetic-only, deterministic, causal evaluation. No production integration.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path
from statistics import mean, median, stdev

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


def generate_series(family: str, seed: int, n: int = N) -> list[float]:
    if family not in FAMILIES:
        raise ValueError(f"unknown family: {family}")
    rng = random.Random(seed)
    y = [0.0] * n
    x = 0.0
    latent = 0.0
    for t in range(1, n):
        if family == "smooth":
            drift = 0.0008 * t
            seasonal = 0.30 * math.sin(t / 19.0) + 0.10 * math.sin(t / 43.0)
            x = 0.82 * x + 0.18 * (seasonal + drift) + rng.gauss(0, 0.025)
            y[t] = 0.78 * y[t-1] + x + rng.gauss(0, 0.045)
        elif family == "abrupt":
            regime = 0.65 if (t // 90) % 2 else -0.45
            scale = 0.035 if (t // 120) % 2 else 0.11
            shock = rng.gauss(0, 0.22) if rng.random() < 0.025 else 0.0
            y[t] = 0.62 * y[t-1] + regime + 0.12 * math.sin(t / 11) + rng.gauss(0, scale) + shock
        elif family == "nonstationary":
            latent = 0.88 * latent + rng.gauss(0, 0.08)
            scale = 0.025 + 0.00010 * t + 0.025 * (1 + math.sin(t / 37))
            interaction = 0.16 * math.tanh(y[t-1] * latent)
            y[t] = 0.55 * y[t-1] + 0.24 * math.sin(t / 17) + interaction + rng.gauss(0, scale)
        else:
            delayed = y[max(0, t-9)]
            gate = 0.65 if (t // 140) % 2 else -0.35
            x = 0.90 * x + 0.10 * (gate + 0.18 * math.sin(t / 23)) + rng.gauss(0, 0.02)
            y[t] = 0.48 * y[t-1] + 0.34 * delayed + x + rng.gauss(0, 0.055)
    return y


def candidate_predictions(history: list[float]) -> list[float]:
    h = history
    last = float(h[-1])
    means = [mean(h[-k:]) for k in (4, 8, 16)]
    ema = last
    for v in h[-24:]:
        ema = 0.22 * float(v) + 0.78 * ema
    if len(h) >= 12:
        yy = h[-12:]
        xbar = 5.5
        ybar = mean(yy)
        denom = sum((i-xbar)**2 for i in range(12))
        slope = sum((i-xbar)*(yy[i]-ybar) for i in range(12)) / denom
        trend = float(yy[-1] + slope)
    else:
        trend = last
    seasonal = float(h[-1] + 0.35 * (h[-1] - h[-min(13, len(h))]))
    return [last, *means, ema, trend, seasonal]


def potercia(errors: list[float]) -> float:
    if not errors:
        return 0.5
    recent_mae = mean(abs(x) for x in errors[-WINDOW:])
    performance = 1.0 / (1.0 + recent_mae)
    prior = errors[-2*WINDOW:-WINDOW]
    if len(prior) < 2:
        inertia = 0.5
    else:
        previous_mae = mean(abs(x) for x in prior)
        inertia = 1.0 / (1.0 + abs(recent_mae-previous_mae)/(previous_mae+1e-9))
    return 0.65 * performance + 0.35 * inertia


def run_seed(family: str, seed: int, arm: str) -> dict:
    y = generate_series(family, seed)
    histories = [[] for _ in range(7)]
    previous_pots = [None for _ in range(7)]
    for t in range(1, WARMUP + 1):
        preds = candidate_predictions(y[max(0, t - 24):t])
        target = y[t]
        for i, prediction in enumerate(preds):
            histories[i].append(prediction-target)
            previous_pots[i] = potercia(histories[i])

    predictions_oos, targets, choices = [], [], []
    score_changes = candidate_changes = 0
    for t in range(WARMUP + 1, N):
        preds = candidate_predictions(y[max(0, t - 24):t])
        maes = [mean(abs(x) for x in h[-HISTORY:]) for h in histories]
        base_scores = [-x for x in maes]
        pots = [potercia(h) for h in histories]
        metas = [0.0 if previous_pots[i] is None else
                 max(-1.0, min(1.0, pots[i]-previous_pots[i]))
                 for i in range(7)]
        scores = list(base_scores)
        scale = max(median(maes), 1e-6)
        if arm in ("Core+Potercia", "Core+Potercia+MetaPotercia"):
            center = mean(pots)
            scores = [s + POT_W*scale*(pots[i]-center) for i,s in enumerate(scores)]
        if arm in ("Core+MetaPotercia", "Core+Potercia+MetaPotercia"):
            center = mean(metas)
            scores = [s + META_W*scale*(metas[i]-center) for i,s in enumerate(scores)]
        choice = 0 if arm == "Baseline" else max(range(7), key=lambda i: scores[i])
        if t >= OOS_START:
            score_changes += int(any(abs(a-b) > 1e-12 for a,b in zip(scores,base_scores)))
            base_choice = max(range(7), key=lambda i: base_scores[i])
            candidate_changes += int(choice != base_choice)
            predictions_oos.append(float(preds[choice]))
            targets.append(float(y[t]))
            choices.append(choice)
        # Decision is fixed before target reveal and state update.
        target = float(y[t])
        for i, prediction in enumerate(preds):
            histories[i].append(float(prediction-target))
            histories[i] = histories[i][-HISTORY:]
            previous_pots[i] = pots[i]

    errors = [p-t for p,t in zip(predictions_oos,targets)]
    return {
        "family": family, "seed": seed, "arm": arm,
        "mae": mean(abs(x) for x in errors),
        "mse": mean(x*x for x in errors),
        "choice_switches": sum(a != b for a,b in zip(choices,choices[1:])),
        "score_change_decisions": score_changes,
        "candidate_change_decisions": candidate_changes,
        "n_oos": len(targets),
    }


def run_seed_all_arms(family: str, seed: int) -> list[dict]:
    """Evaluate all arms on one shared causal trajectory.

    Candidate-error histories do not depend on which arm selects a candidate:
    every arm sees the same candidate forecasts and revealed target. Computing
    this common state once is exactly equivalent to five independent run_seed
    calls, while avoiding five repeated series generations and history updates.
    """
    y = generate_series(family, seed)
    histories = [[] for _ in range(7)]
    previous_pots = [None for _ in range(7)]
    for t in range(1, WARMUP + 1):
        preds = candidate_predictions(y[max(0, t - 24):t])
        target = y[t]
        for i, prediction in enumerate(preds):
            histories[i].append(prediction - target)
            previous_pots[i] = potercia(histories[i])

    state = {
        arm: {
            "predictions_oos": [], "targets": [], "choices": [],
            "score_changes": 0, "candidate_changes": 0,
        }
        for arm in ARMS
    }
    for t in range(WARMUP + 1, N):
        preds = candidate_predictions(y[max(0, t - 24):t])
        maes = [mean(abs(x) for x in h[-HISTORY:]) for h in histories]
        base_scores = [-x for x in maes]
        pots = [potercia(h) for h in histories]
        metas = [
            0.0 if previous_pots[i] is None else
            max(-1.0, min(1.0, pots[i] - previous_pots[i]))
            for i in range(7)
        ]
        scale = max(median(maes), 1e-6)
        base_choice = max(range(7), key=lambda i: base_scores[i])

        for arm in ARMS:
            scores = list(base_scores)
            if arm in ("Core+Potercia", "Core+Potercia+MetaPotercia"):
                center = mean(pots)
                scores = [
                    s + POT_W * scale * (pots[i] - center)
                    for i, s in enumerate(scores)
                ]
            if arm in ("Core+MetaPotercia", "Core+Potercia+MetaPotercia"):
                center = mean(metas)
                scores = [
                    s + META_W * scale * (metas[i] - center)
                    for i, s in enumerate(scores)
                ]
            choice = 0 if arm == "Baseline" else max(
                range(7), key=lambda i: scores[i]
            )
            if t >= OOS_START:
                row = state[arm]
                row["score_changes"] += int(
                    any(abs(a - b) > 1e-12 for a, b in zip(scores, base_scores))
                )
                row["candidate_changes"] += int(choice != base_choice)
                row["predictions_oos"].append(float(preds[choice]))
                row["targets"].append(float(y[t]))
                row["choices"].append(choice)

        # Shared causal update after every arm's decision has been frozen.
        target = float(y[t])
        for i, prediction in enumerate(preds):
            histories[i].append(float(prediction - target))
            histories[i] = histories[i][-HISTORY:]
            previous_pots[i] = pots[i]

    results = []
    for arm in ARMS:
        row = state[arm]
        errors = [
            p - target for p, target in zip(row["predictions_oos"], row["targets"])
        ]
        choices = row["choices"]
        results.append({
            "family": family, "seed": seed, "arm": arm,
            "mae": mean(abs(x) for x in errors),
            "mse": mean(x * x for x in errors),
            "choice_switches": sum(
                a != b for a, b in zip(choices, choices[1:])
            ),
            "score_change_decisions": row["score_changes"],
            "candidate_change_decisions": row["candidate_changes"],
            "n_oos": len(row["targets"]),
        })
    return results


def mean_ci(values: list[float]) -> dict:
    avg = mean(values)
    se = stdev(values) / math.sqrt(len(values)) if len(values) > 1 else 0.0
    return {"mean": avg, "ci95_low": avg-1.96*se, "ci95_high": avg+1.96*se}


def summarize(records: list[dict]) -> dict:
    summary = {}
    for family in FAMILIES:
        family_summary = {}
        for arm in ARMS:
            rs = [r for r in records if r["family"] == family and r["arm"] == arm]
            family_summary[arm] = {"mae": mean_ci([r["mae"] for r in rs]),
                                   "mse": mean_ci([r["mse"] for r in rs]), "n": len(rs)}
        core = {r["seed"]: r for r in records if r["family"] == family and r["arm"] == "Core"}
        meta = {r["seed"]: r for r in records if r["family"] == family and r["arm"] == "Core+MetaPotercia"}
        diffs = [meta[s]["mae"]-core[s]["mae"] for s in sorted(core)]
        family_summary["primary_paired_meta_minus_core"] = {
            **mean_ci(diffs), "wins": sum(d < 0 for d in diffs),
            "losses": sum(d > 0 for d in diffs), "ties": sum(d == 0 for d in diffs),
            "relative_mae_change_pct": 100.0*mean(diffs)/max(mean(core[s]["mae"] for s in core),1e-12)
        }
        summary[family] = family_summary
    return summary


def run_benchmark(seeds: tuple[int, ...] = CONFIRMATORY_SEEDS) -> dict:
    records = []
    for family_index, family in enumerate(FAMILIES):
        for logical_seed in seeds:
            rng_seed = logical_seed + family_index*1_000_000
            for row in run_seed_all_arms(family, rng_seed):
                row["logical_seed"] = logical_seed
                row["rng_seed"] = rng_seed
                records.append(row)
    lookup = {(r["family"],r["logical_seed"],r["arm"]):r for r in records}
    development_diffs = []
    transfer_diffs = []
    for family in FAMILIES[:3]:
        for seed in seeds:
            development_diffs.append(
                lookup[(family,seed,"Core+MetaPotercia")]["mae"] -
                lookup[(family,seed,"Core")]["mae"])
    for seed in seeds:
        transfer_diffs.append(
            lookup[(FAMILIES[3],seed,"Core+MetaPotercia")]["mae"] -
            lookup[(FAMILIES[3],seed,"Core")]["mae"])
    report = {
        "protocol": {
            "version":"cross-generator-v1.1", "families":list(FAMILIES),
            "confirmatory_seeds":list(seeds),
            "family_rng_seed_offsets":{family:i*1_000_000 for i,family in enumerate(FAMILIES)},
            "n":N, "warmup":WARMUP, "pre_oos_online_adaptation_end":OOS_START,
            "oos_start":OOS_START,
            "arms":list(ARMS),
            "primary_contrast":"Core+MetaPotercia minus Core; negative favors MetaPotercia",
            "synthetic_only":True, "transfer_family_is_evaluation_only":True,
            "evaluation_mode":"online_prequential; histories update only after each frozen prediction",
            "execution_mode":"shared_candidate_history_across_arms; exact equivalence tested against independent run_seed",
            "hyperparameters_frozen":True,
            "causal_order":"predict and freeze decision before target reveal and state update",
            "potercia_weight":POT_W, "meta_potercia_weight":META_W,
        },
        "per_family":summarize(records),
        "confirmatory_pooled_primary":mean_ci(development_diffs),
        "transfer_primary":mean_ci(transfer_diffs),
        "mechanism":{
            arm:{
                "score_change_decisions":sum(r["score_change_decisions"] for r in records if r["arm"]==arm),
                "candidate_change_decisions":sum(r["candidate_change_decisions"] for r in records if r["arm"]==arm)
            } for arm in ARMS
        },
        "records":records,
        "limitations":[
            "All observations are synthetic; no real-world efficacy is established.",
            "The transfer family is a synthetic structural holdout, not external-world validation.",
            "Confidence intervals use a normal approximation over paired seed-level differences.",
            "Generator equations are engineering test cases, not universal data distributions."
        ],
    }
    canonical=json.dumps(report,sort_keys=True,separators=(",",":")).encode()
    report["report_sha256"]=hashlib.sha256(canonical).hexdigest()
    return report


if __name__ == "__main__":
    result = run_benchmark()
    output = Path("/tmp/metapotercia_cross_generator_report.json")
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({
        "report_sha256": result["report_sha256"],
        "confirmatory_pooled_primary": result["confirmatory_pooled_primary"],
        "transfer_primary": result["transfer_primary"],
        "output": str(output),
    }, indent=2, sort_keys=True))

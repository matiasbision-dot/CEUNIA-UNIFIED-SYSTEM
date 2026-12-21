#!/usr/bin/env python3
"""Instrumented Ω3.3 synthetic benchmark with explicit cost/risk/inertia proxies.

Cost: paired relative wall-clock runtime overhead vs Core, floored at zero.
Risk: mean of the worst 5% seed-level downside relative-MAE gains (CVaR95).
Inertia: mean regime-response lag divided by the configured detection window.
For smooth/no-shift contexts inertia is undefined and selector promotion must abstain.
Synthetic benchmark only; these proxies are not universal or production-certified.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import time
from pathlib import Path
import numpy as np
import pandas as pd
from experiments.metapotercia_omega_v1 import (
    ARMS, FAMILIES, CONFIG, generate_series, score_episode,
)


def bootstrap_ci(values, reps=20_000, seed=20261222):
    values = np.asarray(values, dtype=float)
    if len(values) < 2:
        raise ValueError("at_least_two_independent_seeds_required")
    rng = np.random.default_rng(seed)
    samples = rng.choice(values, size=(reps, len(values)), replace=True).mean(axis=1)
    return float(np.quantile(samples, .025)), float(np.quantile(samples, .975))


def cvar95_downside(gains):
    downside = np.maximum(0.0, -np.asarray(gains, dtype=float))
    if not len(downside):
        raise ValueError("empty_gain_vector")
    k = max(1, int(np.ceil(.05 * len(downside))))
    return float(np.sort(downside)[-k:].mean())


def derive_guardrail_evidence(raw, *, steps=CONFIG["steps"], bootstrap_reps=20_000,
                              bootstrap_seed=20261222, evidence_ref="local-run"):
    if steps <= CONFIG["oos_start"]:
        raise ValueError("steps_must_exceed_oos_start")
    required = {"family", "seed", "arm", "MAE", "runtime_seconds", "inertia_ratio"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"missing_columns:{sorted(missing)}")
    if raw.duplicated(["family", "seed", "arm"]).any():
        raise ValueError("duplicate_family_seed_arm")
    if (raw["runtime_seconds"] <= 0).any():
        raise ValueError("runtime_must_be_positive")
    core = raw[raw.arm == "Core"][["family", "seed", "MAE", "runtime_seconds"]].rename(
        columns={"MAE": "core_MAE", "runtime_seconds": "core_runtime_seconds"})
    rows = []
    for family in sorted(raw.family.unique()):
        base = core[core.family == family]
        for arm in sorted(set(raw.arm) - {"Core"}):
            cand = raw[(raw.family == family) & (raw.arm == arm)][
                ["family", "seed", "MAE", "runtime_seconds", "inertia_ratio"]]
            pair = cand.merge(base, on=["family", "seed"], how="inner", validate="one_to_one")
            if len(pair) < 2:
                continue
            gains = ((pair.core_MAE - pair.MAE) / pair.core_MAE.clip(lower=1e-12)).to_numpy()
            lo, hi = bootstrap_ci(gains, bootstrap_reps,
                                  bootstrap_seed + sum(map(ord, family + arm)))
            cost = float(max(0.0, (pair.runtime_seconds / pair.core_runtime_seconds).mean() - 1.0))
            inertia_values = pair.inertia_ratio.dropna().to_numpy()
            inertia = float(inertia_values.mean()) if len(inertia_values) else None
            rows.append({
                "family": family, "context": family, "candidate": arm,
                "seed_count": int(len(pair)),
                "sample_count": int(len(pair) * (steps - CONFIG["oos_start"])),
                "mean_relative_gain": float(gains.mean()),
                "ci_lower": lo, "ci_upper": hi, "ci_confidence": 0.95,
                "positive_seed_fraction": float((gains > 0).mean()),
                "incremental_cost": cost,
                "risk": min(1.0, cvar95_downside(gains)),
                "inertia": inertia,
                "inertia_observed_seeds": int(len(inertia_values)),
                "evidence_ref": evidence_ref,
                "selector_status": "ABSTAIN_MISSING_INERTIA" if inertia is None else "READY_FOR_OMEGA32_REPLAY",
            })
    return pd.DataFrame(rows)


def run(seeds, steps, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for family_i, family in enumerate(FAMILIES):
        for seed in range(2000, 2000 + seeds):
            y, changes = generate_series(family, seed + family_i * 100000,
                                         steps, CONFIG["noise_sd"])
            for arm in ARMS:
                started = time.perf_counter()
                row = score_episode(y, changes, arm, seed, family)
                row["runtime_seconds"] = max(time.perf_counter() - started, 1e-9)
                rows.append(row)
    raw = pd.DataFrame(rows)
    raw.to_csv(outdir / "episode_results_guardrails.csv", index=False)
    evidence = derive_guardrail_evidence(raw, steps=steps, evidence_ref="github-actions-run")
    evidence.to_csv(outdir / "omega32_guardrail_evidence.csv", index=False)
    manifest = {}
    for path in sorted(outdir.iterdir()):
        if path.is_file():
            manifest[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    report = {
        "project": "CEUNIA MetaPotercia Ω3.3 guardrail instrumentation",
        "status": "synthetic_experiment",
        "seeds_per_family": seeds, "families": list(FAMILIES), "arms": list(ARMS),
        "steps": steps, "oos_start": CONFIG["oos_start"],
        "independent_unit": "seed-level paired episode",
        "guardrail_definitions": {
            "incremental_cost": "max(0, mean paired runtime_candidate/runtime_core - 1)",
            "risk": "CVaR95 of seed-level downside relative-MAE gain",
            "inertia": "mean detected-or-missed response lag divided by 12-step detection window; missing if context has no true shifts"
        },
        "limitations": [
            "Synthetic data only; not production validation.",
            "Wall-clock cost is environment-sensitive and requires repeated-run stability checks.",
            "CVaR95 is a benchmark downside proxy, not a complete safety risk model.",
            "Inertia is operationalized as response lag to known synthetic shifts, not a universal inertia measure.",
            "Smooth context has no known shifts, so inertia is undefined and Ω3.2 must abstain.",
            "Bootstrap intervals resample independent paired seeds."
        ],
        "files_sha256": manifest
    }
    (outdir / "experiment_report_omega33.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return raw, evidence, report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, default=2000)
    p.add_argument("--steps", type=int, default=520)
    p.add_argument("--out", type=Path, default=Path("artifacts/omega33_guardrails"))
    a = p.parse_args()
    if a.seeds < 2 or a.steps <= CONFIG["oos_start"]:
        raise SystemExit("seeds >= 2 and steps > oos_start required")
    raw, evidence, report = run(a.seeds, a.steps, a.out)
    print(f"episodes={len(raw)} contexts={len(evidence)} output={a.out}")

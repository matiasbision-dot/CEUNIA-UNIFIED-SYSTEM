#!/usr/bin/env python3
"""Build context-level Ω3.2 evidence from the Ω40K episode_results.csv.

Requires pandas and numpy. Resamples independent seeds, not serial time steps.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

ARMS = ("Core", "Core+Potercia", "Core+MetaPotercia",
        "Core+Potercia+MetaPotercia", "Core+MetaPotercia+PuntoAlbedrio")

def build(input_csv: Path, output_csv: Path, *, bootstrap_reps: int = 20_000,
          bootstrap_seed: int = 20_261_221) -> pd.DataFrame:
    df = pd.read_csv(input_csv)
    required = {"seed", "family", "arm", "MAE"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"missing_columns:{sorted(missing)}")
    if df[list(required)].isna().any().any() or (df["MAE"] < 0).any():
        raise ValueError("invalid_or_missing_required_values")
    if df.duplicated(["family", "seed", "arm"]).any():
        raise ValueError("duplicate_family_seed_arm_rows")
    core = df[df.arm == "Core"][["family", "seed", "MAE"]].rename(
        columns={"MAE": "core_MAE"})
    if core.duplicated(["family", "seed"]).any():
        raise ValueError("duplicate_core_pairs")
    rng = np.random.default_rng(bootstrap_seed)
    rows = []
    for family in sorted(df.family.unique()):
        for arm in sorted(set(df.arm) - {"Core"}):
            candidate = df[(df.family == family) & (df.arm == arm)][
                ["family", "seed", "MAE"]]
            paired = candidate.merge(core[core.family == family],
                on=["family", "seed"], how="inner", validate="one_to_one")
            if paired.empty:
                continue
            gains = ((paired.core_MAE - paired.MAE) /
                     paired.core_MAE.clip(lower=1e-12)).to_numpy()
            n = len(gains)
            boot = np.empty(bootstrap_reps)
            for i in range(bootstrap_reps):
                boot[i] = gains[rng.integers(0, n, n)].mean()
            lower, upper = np.quantile(boot, [0.025, 0.975])
            rows.append({
                "family": family, "arm": arm, "independent_seeds": n,
                "episode_oos_horizon_steps": 200,
                "mean_relative_MAE_gain": gains.mean(),
                "positive_seed_fraction": (gains > 0).mean(),
                "relative_gain_ci95_lower": lower,
                "relative_gain_ci95_upper": upper,
                "bootstrap_replicates": bootstrap_reps,
                "bootstrap_seed": bootstrap_seed,
                "incremental_cost": "NOT_MEASURED",
                "risk": "NOT_MEASURED", "inertia": "NOT_MEASURED",
                "selector_omega32_status": "ABSTAIN_MISSING_GUARDRAILS",
            })
    result = pd.DataFrame(rows)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_csv, index=False)
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_results_csv", type=Path)
    parser.add_argument("output_csv", type=Path)
    parser.add_argument("--bootstrap-reps", type=int, default=20_000)
    parser.add_argument("--bootstrap-seed", type=int, default=20_261_221)
    args = parser.parse_args()
    result = build(args.episode_results_csv, args.output_csv,
                   bootstrap_reps=args.bootstrap_reps,
                   bootstrap_seed=args.bootstrap_seed)
    print(result.to_string(index=False))

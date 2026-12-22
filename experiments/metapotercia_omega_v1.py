#!/usr/bin/env python3
"""
CEUNIA MetaPotercia Ω v1.0
Experimental prototype: synthetic online adaptation benchmark.

IMPORTANT:
- Synthetic engineering benchmark only. It does not establish real-world AI capability.
- The composite index and weights are provisional design choices.
- Predictions are recorded before each target is revealed.
- Run a pilot first; use --seeds 100 for the confirmatory configuration.
Dependencies: numpy, pandas, matplotlib
"""

from __future__ import annotations
import argparse
import hashlib
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

FAMILIES = ("smooth", "abrupt", "nonstationary", "delayed_coupling")
ARMS = (
    "Core",
    "Core+Potercia",
    "Core+MetaPotercia",
    "Core+Potercia+MetaPotercia",
    "Core+MetaPotercia+PuntoAlbedrio",
)

# Frozen provisional weights. Treat as a preregistered design choice, not a fact.
WEIGHTS = {"D": 0.20, "T": 0.20, "R": 0.15, "A": 0.15, "E": 0.30}
CONFIG = {
    "alpha_core": 0.15,
    "alpha_low": 0.06,
    "alpha_high": 0.38,
    "alpha_inertia": 0.75,
    "signal_threshold": 1.55,
    "quiet_threshold": 0.82,
    "pa_confirmations": 2,
    "timeliness_window": 12,
    "burn_in": 80,
    "steps": 520,
    "oos_start": 320,
    "noise_sd": 0.12,
    "switch_cost": 0.002,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def generate_series(family: str, seed: int, steps: int, noise_sd: float):
    """Return observations and known regime-change indices for evaluation only."""
    rng = np.random.default_rng(seed)
    t = np.arange(steps, dtype=float)
    changes = []

    if family == "smooth":
        latent = 0.55 * np.sin(t / 37.0) + 0.22 * np.sin(t / 11.0)
        volatility = np.full(steps, 0.04)
    elif family == "abrupt":
        latent = 0.15 * np.sin(t / 23.0)
        for point, jump in ((145, 0.85), (285, -1.05), (415, 0.75)):
            if point < steps:
                latent[point:] += jump
                changes.append(point)
        volatility = np.full(steps, 0.05)
    elif family == "nonstationary":
        latent = 0.35 * np.sin(t / 29.0) + 0.0018 * t
        for point, slope in ((180, 0.004), (350, -0.006)):
            if point < steps:
                latent[point:] += slope * (t[point:] - point)
                changes.append(point)
        volatility = np.full(steps, 0.06)
    elif family == "delayed_coupling":
        driver = np.sin(t / 19.0) + 0.35 * np.sin(t / 7.0)
        latent = np.zeros(steps)
        delay = 9
        latent[delay:] = 0.62 * driver[:-delay]
        for point in (205, 365):
            if point < steps:
                latent[point:] += 0.45 * np.sin((t[point:] - point) / 13.0)
                changes.append(point)
        volatility = np.full(steps, 0.05)
    else:
        raise ValueError(f"Unknown family: {family}")

    # Small observation noise, with a modest temporary disturbance around shifts.
    noise = rng.normal(0.0, noise_sd, size=steps)
    for point in changes:
        end = min(steps, point + 8)
        volatility[point:end] += 0.08
    y = latent + noise + rng.normal(0.0, volatility, size=steps)
    return y, changes


class AdaptiveEMA:
    """Online scalar predictor with five controller variants."""

    def __init__(self, arm: str):
        self.arm = arm
        self.pred = None
        self.alpha = CONFIG["alpha_core"]
        self.alpha_target = self.alpha
        self.err_ema = 0.15
        self.base_err = 0.15
        self.signal_run = 0
        self.cooldown = 0
        self.alpha_trace = []
        self.change_steps = []
        self.change_reasons = []

    def predict(self):
        return float(self.pred if self.pred is not None else 0.0)

    def update(self, y: float, step: int):
        """Called only after prediction and target reveal."""
        residual = y - self.predict()
        abs_err = abs(residual)
        self.err_ema = 0.92 * self.err_ema + 0.08 * abs_err
        self.base_err = 0.995 * self.base_err + 0.005 * abs_err
        ratio = self.err_ema / max(self.base_err, 1e-6)

        old_alpha = self.alpha
        reason = "hold"

        if self.arm == "Core":
            self.alpha = CONFIG["alpha_core"]

        elif self.arm == "Core+Potercia":
            # Potercia: response intensity from surprise, tempered by inertia.
            target = CONFIG["alpha_high"] if ratio > 1.25 else CONFIG["alpha_low"]
            self.alpha = (CONFIG["alpha_inertia"] * self.alpha
                          + (1 - CONFIG["alpha_inertia"]) * target)
            reason = "potercia_adjust"

        elif self.arm in ("Core+MetaPotercia",
                          "Core+Potercia+MetaPotercia",
                          "Core+MetaPotercia+PuntoAlbedrio"):
            # Meta layer decides whether to increase, decrease, or preserve adaptation.
            self.signal_run = self.signal_run + 1 if ratio > CONFIG["signal_threshold"] else 0
            if self.arm == "Core+Potercia+MetaPotercia":
                # Potercia supplies a smoother candidate; meta layer gates it.
                candidate = (CONFIG["alpha_inertia"] * self.alpha
                             + (1 - CONFIG["alpha_inertia"]) * CONFIG["alpha_high"])
            else:
                candidate = CONFIG["alpha_high"]

            if self.arm == "Core+MetaPotercia+PuntoAlbedrio":
                # Explicit pause/evaluation: require persistent evidence and cooldown.
                if self.signal_run >= CONFIG["pa_confirmations"] and self.cooldown == 0:
                    self.alpha = candidate
                    self.cooldown = 5
                    reason = "pa_change"
                elif ratio < CONFIG["quiet_threshold"]:
                    self.alpha = CONFIG["alpha_low"]
                    reason = "pa_reduce"
                else:
                    reason = "pa_hold"
            else:
                if ratio > CONFIG["signal_threshold"]:
                    self.alpha = candidate
                    reason = "meta_increase"
                elif ratio < CONFIG["quiet_threshold"]:
                    self.alpha = CONFIG["alpha_low"]
                    reason = "meta_reduce"
                else:
                    reason = "meta_hold"

            if self.cooldown > 0:
                self.cooldown -= 1

        self.alpha = float(np.clip(self.alpha, 0.02, 0.50))
        if abs(self.alpha - old_alpha) > 0.025:
            self.change_steps.append(step)
            self.change_reasons.append(reason)

        if self.pred is None:
            self.pred = float(y)
        else:
            self.pred = self.pred + self.alpha * residual

        self.alpha_trace.append(self.alpha)
        return residual


def score_episode(y, changes, arm, seed, family):
    model = AdaptiveEMA(arm)
    preds, losses, alphas = [], [], []
    for step, target in enumerate(y):
        p = model.predict()                      # prediction frozen first
        preds.append(p)
        losses.append((target - p) ** 2)
        model.update(float(target), step)         # reveal/update afterwards
        alphas.append(model.alpha)

    start = CONFIG["oos_start"]
    oos_loss = np.asarray(losses[start:], dtype=float)
    oos_mae = float(np.mean(np.sqrt(oos_loss)))
    oos_mse = float(np.mean(oos_loss))

    # Detection is evaluated only after the fact against known synthetic change points.
    # A controller action within the window after a shift is a detection.
    event_actions = [s for s in model.change_steps if s >= start]
    true_events = [c for c in changes if c >= start]
    matched_actions, delays = set(), []
    response_lags = []
    detected = 0
    for c in true_events:
        candidates = [s for s in event_actions
                      if c <= s <= c + CONFIG["timeliness_window"]]
        if candidates:
            first = min(candidates)
            detected += 1
            matched_actions.add(first)
            delays.append(first - c)
            response_lags.append(first - c)
        else:
            # A missed response receives the full detection window as a conservative lag.
            response_lags.append(CONFIG["timeliness_window"])
    mean_response_lag = (float(np.mean(response_lags)) if response_lags else float("nan"))
    inertia_ratio = (mean_response_lag / CONFIG["timeliness_window"]
                     if response_lags else float("nan"))
    tp = detected
    fp = max(0, len(event_actions) - len(matched_actions))
    fn = max(0, len(true_events) - detected)
    precision = tp / (tp + fp) if tp + fp else (1.0 if not true_events else 0.0)
    recall = tp / (tp + fn) if tp + fn else 1.0
    D = (2 * precision * recall / (precision + recall)
         if precision + recall else 0.0)

    if true_events:
        per_event = []
        for c in true_events:
            ds = [s - c for s in event_actions
                  if c <= s <= c + CONFIG["timeliness_window"]]
            per_event.append(math.exp(-min(ds) / CONFIG["timeliness_window"]) if ds else 0.0)
        T = float(np.mean(per_event))
    else:
        # No true shift: reward not inventing urgent responses.
        T = float(1.0 if not event_actions else max(0.0, 1.0 - len(event_actions) / 10.0))

    opportunities = max(1, len(alphas) - start)
    R = float(np.clip(1.0 - len(event_actions) / opportunities * 20.0, 0.0, 1.0))

    # Ex-post oracle intensity profile used only for scoring, never fed to controller.
    ideal = np.full(len(alphas), CONFIG["alpha_low"])
    for c in changes:
        ideal[c:min(len(ideal), c + CONFIG["timeliness_window"] + 1)] = CONFIG["alpha_high"]
    A = float(np.clip(1.0 - np.mean(np.abs(np.asarray(alphas[start:]) - ideal[start:])) / 0.50,
                      0.0, 1.0))

    return {
        "seed": seed, "family": family, "arm": arm,
        "MAE": oos_mae, "MSE": oos_mse,
        "D_detection_F1": D, "T_timeliness": T,
        "R_stability": R, "A_intensity_adequacy": A,
        "switches": len(event_actions),
        "mean_alpha": float(np.mean(alphas[start:])),
        "true_shift_count": len(true_events),
        "mean_response_lag_steps": mean_response_lag,
        "inertia_ratio": inertia_ratio,
    }


def paired_bootstrap_ci(values, rng, reps=3000):
    values = np.asarray(values, dtype=float)
    if len(values) < 2:
        return float(np.mean(values)), float("nan"), float("nan")
    samples = rng.choice(values, size=(reps, len(values)), replace=True).mean(axis=1)
    return float(values.mean()), float(np.quantile(samples, 0.025)), float(np.quantile(samples, 0.975))


def run_experiment(seeds: int, steps: int, outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for family_i, family in enumerate(FAMILIES):
        for seed in range(2000, 2000 + seeds):
            y, changes = generate_series(family, seed + family_i * 100000,
                                         steps, CONFIG["noise_sd"])
            for arm in ARMS:
                rows.append(score_episode(y, changes, arm, seed, family))
    raw = pd.DataFrame(rows)

    # E is normalized against Core within each family/seed. Positive relative
    # improvement maps upward; clipping keeps the provisional component in [0,1].
    core = raw[raw.arm == "Core"][["seed", "family", "MAE"]].rename(columns={"MAE": "core_MAE"})
    raw = raw.merge(core, on=["seed", "family"], how="left")
    raw["relative_MAE_gain"] = (raw["core_MAE"] - raw["MAE"]) / raw["core_MAE"].clip(lower=1e-9)
    raw["E_effectiveness"] = np.clip(0.5 + raw["relative_MAE_gain"], 0.0, 1.0)

    for k, w in WEIGHTS.items():
        source = {"D": "D_detection_F1", "T": "T_timeliness",
                  "R": "R_stability", "A": "A_intensity_adequacy",
                  "E": "E_effectiveness"}[k]
        raw[f"weighted_{k}"] = w * raw[source]
    raw["MetaPotercia_Omega"] = 100 * sum(raw[f"weighted_{k}"] for k in WEIGHTS)

    summary = raw.groupby(["family", "arm"], as_index=False).agg(
        episodes=("MAE", "count"),
        MAE_mean=("MAE", "mean"), MAE_sd=("MAE", "std"),
        MSE_mean=("MSE", "mean"),
        MetaPotercia_Omega_mean=("MetaPotercia_Omega", "mean"),
        D_mean=("D_detection_F1", "mean"),
        T_mean=("T_timeliness", "mean"),
        R_mean=("R_stability", "mean"),
        A_mean=("A_intensity_adequacy", "mean"),
        E_mean=("E_effectiveness", "mean"),
        switches_mean=("switches", "mean"),
    )

    # Paired seed-level contrasts versus Core. Negative MAE difference is better.
    paired = raw.pivot_table(index=["family", "seed"], columns="arm", values="MAE").reset_index()
    contrast_rows = []
    rng = np.random.default_rng(93471)
    for arm in ARMS:
        if arm == "Core":
            continue
        for family in FAMILIES:
            subset = paired[paired.family == family]
            diff = (subset[arm] - subset["Core"]).to_numpy()
            mean, lo, hi = paired_bootstrap_ci(diff, rng)
            contrast_rows.append({
                "family": family, "arm_vs_Core": arm,
                "mean_paired_MAE_difference": mean,
                "bootstrap_CI95_low": lo, "bootstrap_CI95_high": hi,
                "seeds": len(diff),
                "interpretation": ("improvement" if hi < 0 else
                                   "deterioration" if lo > 0 else "inconclusive"),
            })
    contrasts = pd.DataFrame(contrast_rows)

    raw.to_csv(outdir / "episode_results.csv", index=False)
    summary.to_csv(outdir / "summary_by_family_and_arm.csv", index=False)
    contrasts.to_csv(outdir / "paired_MAE_contrasts.csv", index=False)

    # Figures
    overall = raw.groupby("arm", as_index=False).agg(
        MAE=("MAE", "mean"), MP=("MetaPotercia_Omega", "mean"))
    plt.figure(figsize=(10, 5))
    plt.bar(overall["arm"], overall["MAE"])
    plt.ylabel("Mean out-of-sample MAE (lower is better)")
    plt.title("CEUNIA MetaPotercia Ω v1.0: MAE by experimental arm")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(outdir / "mae_by_arm.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 5))
    plt.bar(overall["arm"], overall["MP"])
    plt.ylabel("Provisional MetaPotercia Ω index (0–100)")
    plt.title("CEUNIA MetaPotercia Ω v1.0: composite index by arm")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(outdir / "metapotercia_index_by_arm.png", dpi=160)
    plt.close()

    # Explicit methodological report
    report = {
        "project": "CEUNIA MetaPotercia Ω v1.0",
        "status": "experimental_prototype",
        "data_type": "synthetic_only",
        "seeds_per_family": seeds,
        "families": list(FAMILIES),
        "arms": list(ARMS),
        "steps": steps,
        "oos_start": CONFIG["oos_start"],
        "oos_points_per_episode": steps - CONFIG["oos_start"],
        "prediction_protocol": "predict first, reveal target, then update",
        "index_weights": WEIGHTS,
        "index_status": "provisional; weights and component definitions require sensitivity analysis",
        "limitations": [
            "Synthetic data only; no real-world external validation.",
            "The regime generator and oracle intensity profile are engineering test fixtures.",
            "The composite index is a design hypothesis, not a validated universal measure.",
            "Detection, timeliness, stability and adequacy depend on operational definitions and thresholds.",
            "Bootstrap intervals summarize paired seed-level contrasts; they do not establish generalization beyond these generators."
        ],
        "reproducibility": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "matplotlib": __import__("matplotlib").__version__,
        },
        "configuration": CONFIG,
        "files": {},
    }
    (outdir / "experiment_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Hash manifest excludes itself.
    for path in sorted(outdir.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            report["files"][path.name] = sha256_file(path)
    (outdir / "experiment_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [f"{sha256_file(p)}  {p.name}" for p in sorted(outdir.iterdir())
             if p.is_file() and p.name != "SHA256SUMS.txt"]
    (outdir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return raw, summary, contrasts, overall


def main():
    parser = argparse.ArgumentParser(description="CEUNIA MetaPotercia Ω v1.0")
    parser.add_argument("--seeds", type=int, default=20,
                        help="seeds per synthetic family; use 100 for confirmatory run")
    parser.add_argument("--steps", type=int, default=CONFIG["steps"])
    parser.add_argument("--out", type=Path, default=Path("metapotercia_omega_results"))
    args = parser.parse_args()
    if args.seeds < 2:
        raise SystemExit("--seeds must be at least 2")
    if args.steps <= CONFIG["oos_start"]:
        raise SystemExit("--steps must be greater than oos_start")
    raw, summary, contrasts, overall = run_experiment(args.seeds, args.steps, args.out)
    print("\n=== CEUNIA MetaPotercia Ω v1.0 ===")
    print(f"Rows: {len(raw)} | seeds/family: {args.seeds} | synthetic episodes: {args.seeds * len(FAMILIES)}")
    print("\nOverall results:")
    print(overall.to_string(index=False))
    print("\nPaired MAE contrasts vs Core:")
    print(contrasts.to_string(index=False))
    print(f"\nEvidence saved to: {args.out.resolve()}")
    print("Read experiment_report.json and limitations before interpreting results.")


if __name__ == "__main__":
    main()
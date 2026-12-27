"""Synthetic-only threshold sensitivity and regime audit for CEUNIA Omega11 drift monitoring."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ceunia.drift_monitor import DriftPolicy, ForecastDriftMonitor

WINDOW = 5
RELATIVE_THRESHOLDS = (0.25, 0.50, 1.00)
ABSOLUTE_THRESHOLDS = (5.0, 10.0, 20.0)
REPLICATES = 20


def build_series(regime, seed):
    rng = random.Random(seed)
    base = [10.0 + rng.uniform(-1.0, 1.0) for _ in range(10)]
    if regime == "stable":
        return base + [10.0 + rng.uniform(-1.0, 1.0) for _ in range(15)], None
    if regime == "abrupt":
        return base + [40.0 + rng.uniform(-2.0, 2.0) for _ in range(15)], 10
    if regime == "gradual":
        tail = [10.0 + (i + 1) * 2.0 + rng.uniform(-1.0, 1.0) for i in range(15)]
        return base + tail, 10
    if regime == "transient":
        tail = [10.0 + rng.uniform(-1.0, 1.0) for _ in range(15)]
        tail[2] = 90.0
        return base + tail, None
    raise ValueError("unknown_regime")


def first_alert(values, relative_threshold, absolute_threshold):
    monitor = ForecastDriftMonitor(policy=DriftPolicy(
        window_size=WINDOW,
        min_relative_increase=relative_threshold,
        min_absolute_increase=absolute_threshold,
    ))
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    for i, error in enumerate(values):
        result = monitor.add_settled({
            "forecast_id": f"synthetic-{i}",
            "observed_at": (start + timedelta(minutes=i)).isoformat(),
            "absolute_error": error,
            "baseline_absolute_error": 10.0,
        })
        if result["drift_detected"]:
            return i
    return None


def run():
    grid = []
    for relative in RELATIVE_THRESHOLDS:
        for absolute in ABSOLUTE_THRESHOLDS:
            outcomes = {}
            for regime in ("stable", "abrupt", "gradual", "transient"):
                alerts = []
                delays = []
                for seed in range(REPLICATES):
                    values, change_index = build_series(regime, seed)
                    alert = first_alert(values, relative, absolute)
                    alerts.append(alert)
                    if change_index is not None and alert is not None:
                        delays.append(alert - change_index)
                outcomes[regime] = {
                    "replicates": REPLICATES,
                    "alert_count": sum(x is not None for x in alerts),
                    "alert_rate": sum(x is not None for x in alerts) / REPLICATES,
                    "mean_detection_delay_observations": (
                        sum(delays) / len(delays) if delays else None
                    ),
                    "missed_change_count": (
                        sum(x is None for x in alerts) if change_index is not None else None
                    ),
                }
            grid.append({
                "min_relative_increase": relative,
                "min_absolute_increase": absolute,
                "regimes": outcomes,
            })
    report = {
        "schema": "CEUNIA-OMEGA11-DRIFT-SENSITIVITY-1.0",
        "evidence_status": "SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE",
        "real_environment_connected": False,
        "human_pilot_authorized": False,
        "model_updated": False,
        "actions_executed": False,
        "window_size": WINDOW,
        "replicates_per_regime_and_threshold_pair": REPLICATES,
        "threshold_grid": {
            "relative_increase": list(RELATIVE_THRESHOLDS),
            "absolute_increase": list(ABSOLUTE_THRESHOLDS),
        },
        "regime_definitions": {
            "stable": "bounded noise around a stable error level",
            "abrupt": "persistent step increase after ten observations",
            "gradual": "progressive increase after ten observations",
            "transient": "one isolated spike followed by stable errors",
        },
        "interpretation": (
            "Synthetic sensitivity analysis only. Alert rates are not real-world "
            "false-positive or detection probabilities and do not calibrate production thresholds."
        ),
        "results": grid,
    }
    path = Path("/tmp/ceunia_omega11_drift_sensitivity_synthetic_report.json")
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    run()

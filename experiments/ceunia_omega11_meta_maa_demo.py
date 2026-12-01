"""Synthetic-only deterministic Meta-MAA demonstration."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ceunia.environment_observer import EnvironmentSignals
from ceunia.meta_environment_observer import MetaMAA, MetaMAAPolicy

observer = MetaMAA(policy=MetaMAAPolicy(history_limit=8, forecast_window=4, persistence_count=3))
results = []
start = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
for minute, latency in enumerate((110, 125, 145, 1650, 1720, 1810, 1900, 2100)):
    signal = EnvironmentSignals(
        observed_at=start + timedelta(minutes=minute),
        latency_ms=latency,
        available=True,
        error_count=1 if latency >= 1500 else 0,
        connection_lost=False,
    )
    results.append(observer.observe(signal))

report = {
    "schema": "CEUNIA-OMEGA11-META-MAA-SYNTHETIC-DEMO-1.0",
    "status": "SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE",
    "observations": results,
    "real_environment_connected": False,
    "human_pilot_authorized": False,
    "actions_executed": False,
}
output = Path("/tmp/ceunia_omega11_meta_maa_synthetic_report.json")
output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "status": report["status"],
    "history_size": observer.history_size,
    "persistent_degradation_detected": results[-1]["persistent_degradation_detected"],
    "forecast": results[-1]["latency_forecast"],
    "output": str(output),
}, sort_keys=True))

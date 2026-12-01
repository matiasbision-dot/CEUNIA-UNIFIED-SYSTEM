"""Synthetic-only demonstration of the CEUNIA Ω11 environmental observer."""
import json
from datetime import datetime, timezone
from pathlib import Path

from ceunia.environment_observer import EnvironmentSignals, observe_environment

samples = [
    EnvironmentSignals(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc), 120, True, 0, False),
    EnvironmentSignals(datetime(2026, 12, 1, 12, 1, tzinfo=timezone.utc), 1800, True, 1, False),
    EnvironmentSignals(datetime(2026, 12, 1, 12, 2, tzinfo=timezone.utc), 6000, True, 3, True),
]
report = {
    "schema": "CEUNIA-OMEGA11-MAA-SYNTHETIC-DEMO-1.0",
    "status": "SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE",
    "observations": [observe_environment(sample) for sample in samples],
    "real_environment_connected": False,
    "human_pilot_authorized": False,
}
output = Path("/tmp/ceunia_omega11_environment_observer_synthetic_report.json")
output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "status": report["status"],
    "classifications": [item["status"] for item in report["observations"]],
    "recommendations": [item["recommendation"] for item in report["observations"]],
    "output": str(output),
}, sort_keys=True))

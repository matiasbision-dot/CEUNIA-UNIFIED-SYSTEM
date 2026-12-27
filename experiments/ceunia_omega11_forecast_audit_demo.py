"""Synthetic-only prequential forecast audit demonstration."""
import json
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ceunia.forecast_audit import ForecastAudit

latencies = [105, 112, 108, 118, 125, 121, 145, 160, 154, 170, 166, 180]
start = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
audit = ForecastAudit(history_limit=64)
prior = []

for index, observed in enumerate(latencies):
    issue_time = start + timedelta(minutes=2 * index)
    if prior:
        prediction = statistics.median(prior[-5:])
        baseline = prior[-1]
    else:
        prediction = observed
        baseline = observed
    forecast_id = f"synthetic-{index:02d}"
    audit.issue(forecast_id, issued_at=issue_time, predicted_value=prediction, baseline_predicted_value=baseline)
    audit.settle(forecast_id, observed_at=issue_time + timedelta(minutes=1), observed_value=observed)
    prior.append(observed)

report = {
    "schema": "CEUNIA-OMEGA11-FORECAST-AUDIT-SYNTHETIC-1.0",
    "evidence_status": "SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE",
    "metrics": audit.metrics(),
    "n_synthetic_observations": len(latencies),
    "real_environment_connected": False,
    "human_pilot_authorized": False,
    "model_updated_from_outcomes": False,
    "actions_executed": False,
}
output = Path("/tmp/ceunia_omega11_forecast_audit_synthetic_report.json")
output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({"status": report["evidence_status"], **report["metrics"], "output": str(output)}, sort_keys=True))

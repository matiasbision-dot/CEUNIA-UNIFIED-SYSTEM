"""Synthetic-only demonstration of the conservative drift decision gate."""
import json
from pathlib import Path
from ceunia.drift_decision_gate import DriftDecisionGate, DriftDecisionPolicy

gate = DriftDecisionGate(policy=DriftDecisionPolicy(confirmation_count=2, uncertainty_fraction=.8))
signals = [
    {"drift_detected": False, "absolute_increase": 2, "relative_increase": .1},
    {"drift_detected": False, "absolute_increase": 8.5, "relative_increase": .2},
    {"drift_detected": True, "absolute_increase": 12, "relative_increase": .6},
    {"drift_detected": False, "absolute_increase": 3, "relative_increase": .1},
    {"drift_detected": True, "absolute_increase": 12, "relative_increase": .6},
    {"drift_detected": True, "absolute_increase": 14, "relative_increase": .8},
]
results = [gate.evaluate(x, absolute_threshold=10, relative_threshold=.5) for x in signals]
report = {
    "schema": "CEUNIA-OMEGA11-DRIFT-DECISION-GATE-1.0",
    "evidence_status": "SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE",
    "real_environment_connected": False,
    "human_pilot_authorized": False,
    "model_updated": False,
    "actions_executed": False,
    "input_signals": len(signals),
    "results": results,
    "final_state": results[-1]["state"],
}
Path("/tmp/ceunia_omega11_drift_decision_gate_synthetic_report.json").write_text(
    json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(report, indent=2, sort_keys=True))

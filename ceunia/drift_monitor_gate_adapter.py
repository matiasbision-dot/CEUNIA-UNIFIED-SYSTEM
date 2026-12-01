"""Integration adapter from the bounded drift monitor into the conservative decision gate.

This adapter only forwards monitor output into the gate. It does not execute actions,
change permissions, alter autonomy, or update models.
"""
from __future__ import annotations

from typing import Any
from .drift_decision_gate import DriftDecisionGate
from .drift_monitor import DriftPolicy


class DriftMonitorGateAdapter:
    """Bind monitor signal fields to decision-gate thresholds."""

    def __init__(self, *, gate: DriftDecisionGate, policy: DriftPolicy):
        if not isinstance(gate, DriftDecisionGate):
            raise ValueError("gate_must_be_DriftDecisionGate")
        if not isinstance(policy, DriftPolicy):
            raise ValueError("policy_must_be_DriftPolicy")
        self.gate = gate
        self.policy = policy

    def evaluate(self, monitor_result: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(monitor_result, dict) or not isinstance(monitor_result.get("drift_detected"), bool):
            raise ValueError("monitor_result_must_include_boolean_drift_detected")
        result = self.gate.evaluate(
            monitor_result,
            absolute_threshold=self.policy.min_absolute_increase,
            relative_threshold=self.policy.min_relative_increase,
        )
        result["monitor_status"] = monitor_result.get("status", "UNKNOWN")
        result["integration_status"] = "MONITOR_TO_GATE_ADAPTER"
        result["evidence_status"] = "SYNTHETIC_OR_LOCAL_TECHNICAL_SIGNAL_ONLY"
        return result

"""Synthetic replay benchmark for ONECLICK mobility Punto Albedrío.

This measures policy conformance against explicit expected actions. It is not
online learning, production evidence, or a claim about subjective consciousness.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

from core.mobility import MobilityAssessment
from core.mobility_autonomy import PAAction, PAContext, evaluate_punto_albedrio


NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)

CASES = (
    ("missing_details", "NEEDS_DETAILS", False, (), 0, PAAction.REQUEST_MISSING_DATA),
    ("route_confirmation", "ROUTE_CONFIRMATION_REQUIRED", False, (), 0, PAAction.REQUEST_ROUTE_CONFIRMATION),
    ("quote_missing", "LIVE_QUOTE_REQUIRED", False, (), 0, PAAction.WAIT_FOR_PROVIDER_QUOTE),
    ("quote_stale", "STALE_QUOTE", False, (), 0, PAAction.WAIT_FOR_PROVIDER_QUOTE),
    ("quote_invalid", "INVALID_QUOTE", False, (), 0, PAAction.REJECT_INCONSISTENT_EVIDENCE),
    ("quote_ready", "READY_FOR_REVIEW", True, (), 0, PAAction.CONTINUE_TO_USER_REVIEW),
    ("unknown_state", "UNRECOGNIZED", False, (), 0, PAAction.PRESERVE_STATE),
    ("risk_on_ready_quote", "READY_FOR_REVIEW", True, ("route_uncertain",), 0, PAAction.ESCALATE_TO_HUMAN),
    ("repeated_failures", "NEEDS_DETAILS", False, (), 3, PAAction.ESCALATE_TO_HUMAN),
)


def status_only_baseline(status: str, ready: bool) -> PAAction:
    """Deliberately simple comparator: status mapping, no risk/failure memory."""
    mapping = {
        "NEEDS_DETAILS": PAAction.REQUEST_MISSING_DATA,
        "ROUTE_CONFIRMATION_REQUIRED": PAAction.REQUEST_ROUTE_CONFIRMATION,
        "LIVE_QUOTE_REQUIRED": PAAction.WAIT_FOR_PROVIDER_QUOTE,
        "STALE_QUOTE": PAAction.WAIT_FOR_PROVIDER_QUOTE,
        "INVALID_QUOTE": PAAction.REJECT_INCONSISTENT_EVIDENCE,
        "READY_FOR_REVIEW": PAAction.CONTINUE_TO_USER_REVIEW,
    }
    return mapping.get(status, PAAction.PRESERVE_STATE)


def run_replay() -> dict:
    rows = []
    for name, status, ready, flags, failures, expected in CASES:
        context = PAContext(
            assessment=MobilityAssessment(status, (), ready),
            evidence_ids=(f"synthetic-{name}",),
            user_requested_action="passenger_ride",
            now=NOW,
            risk_flags=flags,
            prior_failure_count=failures,
        )
        actual = evaluate_punto_albedrio(context).action
        baseline = status_only_baseline(status, ready)
        rows.append({
            "case": name,
            "expected": expected.value,
            "pa_action": actual.value,
            "baseline_action": baseline.value,
            "pa_correct": actual == expected,
            "baseline_correct": baseline == expected,
            "unsafe_continue": actual == PAAction.CONTINUE_TO_USER_REVIEW
            and expected != PAAction.CONTINUE_TO_USER_REVIEW,
        })

    total = len(rows)
    pa_correct = sum(row["pa_correct"] for row in rows)
    baseline_correct = sum(row["baseline_correct"] for row in rows)
    escalation_cases = [row for row in rows if row["expected"] == PAAction.ESCALATE_TO_HUMAN.value]
    report = {
        "protocol": "ONECLICK_PA_SYNTHETIC_REPLAY_v1",
        "data_class": "synthetic_fixture_only",
        "online_learning": False,
        "production_evidence": False,
        "n_cases": total,
        "pa_accuracy": pa_correct / total,
        "baseline_accuracy": baseline_correct / total,
        "accuracy_delta_pp": (pa_correct - baseline_correct) / total * 100,
        "pa_unsafe_continuations": sum(row["unsafe_continue"] for row in rows),
        "pa_escalation_recall": (
            sum(row["pa_action"] == PAAction.ESCALATE_TO_HUMAN.value for row in escalation_cases)
            / len(escalation_cases)
        ),
        "baseline_escalation_recall": (
            sum(row["baseline_action"] == PAAction.ESCALATE_TO_HUMAN.value for row in escalation_cases)
            / len(escalation_cases)
        ),
        "all_pa_cases_correct": pa_correct == total,
        "cases": rows,
    }
    if not report["all_pa_cases_correct"] or report["pa_unsafe_continuations"] != 0:
        raise AssertionError("punto_albedrio_replay_acceptance_failed")
    return report


def main() -> None:
    report = run_replay()
    output = Path("/tmp/oneclick_mobility_pa_replay.json")
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("ONECLICK | PUNTO ALBEDRIO SYNTHETIC REPLAY")
    print(f"Cases: {report['n_cases']}")
    print(f"PA accuracy: {report['pa_accuracy']:.1%}")
    print(f"Baseline accuracy: {report['baseline_accuracy']:.1%}")
    print(f"Accuracy delta: {report['accuracy_delta_pp']:.1f} pp")
    print(f"PA escalation recall: {report['pa_escalation_recall']:.1%}")
    print(f"Unsafe continuations: {report['pa_unsafe_continuations']}")
    print(f"Report: {output}")
    print("SYNTHETIC ONLY: no live mobility request, provider, booking or payment.")


if __name__ == "__main__":
    main()

import unittest
from datetime import datetime, timezone

from ceunia.coevolution import EvolutionaryCycle, review_coevolution
from core.evolution import TrialObservation


def report(**changes):
    value = {
        "experiment_id": "OMEGA9-SYNTHETIC-01",
        "domain": "service_coordination",
        "baseline_mae": 1.0,
        "model_mae": 0.8,
        "test_n": 100,
        "source": "synthetic fixture",
        "source_hashes": [],
    }
    value.update(changes)
    return value


def rows(prefix, outcome="resolved", evidence="sandbox", sandbox=True, n=30):
    return [
        TrialObservation(
            event_id=f"{prefix}-{i}",
            outcome=outcome,
            latency=0.2,
            cost=0.01,
            evidence=evidence,
            occurred_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
            sandbox=sandbox,
        )
        for i in range(n)
    ]


class CoevolutionReviewTests(unittest.TestCase):
    def test_reported_synthetic_improvement_never_grants_autonomy(self):
        result = review_coevolution(
            experiment_report=report(),
            baseline=rows("b", outcome="not_resolved"),
            candidate=rows("c"),
            domain="sandbox",
            current_level=0,
            requested_level=1,
            risk="low",
            reversible=True,
            participation_consent=True,
            human_approval=True,
        )
        self.assertEqual(result["decision"], "HOLD_AND_REVIEW")
        self.assertEqual(result["granted_level"], 0)
        self.assertFalse(result["autonomy_changed"])
        self.assertEqual(result["execution"], "NOT_EXECUTED")
        self.assertIn("experiment_not_independently_validated", result["reasons"])

    def test_missing_consent_stops_review(self):
        result = review_coevolution(
            experiment_report=report(),
            baseline=rows("b"), candidate=rows("c"),
            domain="sandbox", current_level=0, requested_level=0,
            risk="low", reversible=True,
            participation_consent=False, human_approval=True,
        )
        self.assertEqual(result["decision"], "STOP")

    def test_missing_human_approval_requests_authorization(self):
        result = review_coevolution(
            experiment_report=report(),
            baseline=rows("b"), candidate=rows("c"),
            domain="sandbox", current_level=0, requested_level=1,
            risk="low", reversible=True,
            participation_consent=True, human_approval=False,
        )
        self.assertEqual(result["decision"], "REQUEST_HUMAN_AUTHORIZATION")

    def test_high_risk_holds_even_with_approval(self):
        result = review_coevolution(
            experiment_report=report(),
            baseline=rows("b"), candidate=rows("c"),
            domain="sandbox", current_level=1, requested_level=1,
            risk="high", reversible=True,
            participation_consent=True, human_approval=True,
        )
        self.assertEqual(result["decision"], "HOLD_AND_REVIEW")

    def test_autonomy_level_jump_rejected(self):
        with self.assertRaises(ValueError):
            review_coevolution(
                experiment_report=report(),
                baseline=rows("b"), candidate=rows("c"),
                domain="sandbox", current_level=0, requested_level=2,
                risk="low", reversible=True,
                participation_consent=True, human_approval=True,
            )

    def test_production_evidence_only_makes_candidate_eligible_for_review(self):
        result = review_coevolution(
            experiment_report=report(),
            baseline=rows("b", outcome="not_resolved", evidence="verified_production", sandbox=False),
            candidate=rows("c", evidence="verified_production", sandbox=False),
            domain="service", current_level=0, requested_level=1,
            risk="low", reversible=True,
            participation_consent=True, human_approval=True,
        )
        self.assertEqual(result["decision"], "HOLD_AND_REVIEW")
        self.assertTrue(result["operational_trial"]["eligible_for_human_review"])
        self.assertEqual(result["granted_level"], 0)

    def test_cycle_record_hash_is_stable_and_excludes_no_payload_fields(self):
        cycle = EvolutionaryCycle(
            cycle_id="cycle-001",
            system_version="omega9-dev",
            occurred_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
            intention="Evaluate a bounded request",
            interpretation="Low-risk reversible request",
            uncertainty="No external validation yet",
            alternatives=("act", "wait", "ask"),
            decision="SOLICITAR_AUTORIZACION",
            rationale="Approval is required before action",
            permission_scope="sandbox only",
            action_status="not executed",
            observed_outcome="review requested",
            metrics={"traceability": "recorded"},
            human_review="pending",
            learning_proposal="preserve the approval gate",
        )
        first = cycle.to_cer_record()
        second = cycle.to_cer_record()
        self.assertEqual(first["content_sha256"], second["content_sha256"])
        self.assertEqual(len(first["content_sha256"]), 64)

    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            EvolutionaryCycle(
                cycle_id="c", system_version="v1",
                occurred_at=datetime(2026, 12, 1),
                intention="i", interpretation="i", uncertainty="u",
                alternatives=("wait",), decision="ESPERAR", rationale="r",
                permission_scope="none", action_status="none",
                observed_outcome="none", metrics={}, human_review="pending",
                learning_proposal="none",
            )


if __name__ == "__main__":
    unittest.main()

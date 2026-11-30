"""Tests for evidence-gated continuous improvement."""
import unittest
from datetime import datetime, timezone, timedelta
from core.evolution import TrialObservation, assess_improvement

NOW = datetime(2026, 11, 29, tzinfo=timezone.utc)

def batch(prefix, resolved, *, sandbox=False, latency=1000, cost=100):
    rows = []
    for i in range(30):
        outcome = "resolved" if i < resolved else "not_resolved"
        rows.append(TrialObservation(
            f"{prefix}-{i}", outcome, latency, cost, "verified_test_fixture",
            NOW + timedelta(seconds=i), sandbox
        ))
    return rows

class EvolutionTests(unittest.TestCase):
    def test_improved_candidate_is_only_eligible_for_human_review(self):
        result = assess_improvement(
            baseline=batch("b", 21), candidate=batch("c", 25),
            minimum_sample=30, require_production_evidence=False)
        self.assertTrue(result.eligible)
        self.assertEqual(result.decision, "ELIGIBLE_FOR_HUMAN_REVIEW")
        self.assertGreater(result.resolved_rate_delta, 0)

    def test_small_sample_holds(self):
        result = assess_improvement(
            baseline=batch("b", 21)[:10], candidate=batch("c", 25)[:10],
            minimum_sample=30, require_production_evidence=False)
        self.assertFalse(result.eligible)
        self.assertIn("insufficient_sample", result.reasons)

    def test_sandbox_never_qualifies_for_production_review(self):
        result = assess_improvement(
            baseline=batch("b", 21, sandbox=True),
            candidate=batch("c", 25, sandbox=True), minimum_sample=30)
        self.assertFalse(result.eligible)
        self.assertIn("sandbox_evidence_not_eligible_for_production_decision", result.reasons)

    def test_regression_holds(self):
        result = assess_improvement(
            baseline=batch("b", 25), candidate=batch("c", 15),
            minimum_sample=30, require_production_evidence=False)
        self.assertFalse(result.eligible)
        self.assertIn("resolution_rate_regression", result.reasons)

    def test_duplicate_events_rejected(self):
        rows = batch("b", 21)
        rows[1] = rows[0]
        with self.assertRaisesRegex(ValueError, "duplicate_event_id"):
            assess_improvement(baseline=rows, candidate=batch("c", 25),
                               minimum_sample=30, require_production_evidence=False)

if __name__ == "__main__":
    unittest.main()

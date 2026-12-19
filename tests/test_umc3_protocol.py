import unittest
from datetime import datetime, timedelta, timezone

from ceunia.integration.umc3_protocol import (
    EpistemicStatus, IndependentReview, ObservationLayer, ObservationRecord,
    ReviewFinding, UMCLevel, assess_umc3,
)

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def record(record_id, layer, parent=None, system="agent-A", status=EpistemicStatus.UNKNOWN):
    return ObservationRecord(
        record_id=record_id, system_id=system, system_version="0.1",
        context_id="context-1", layer=layer, status=status,
        claim=f"claim for {record_id}", source_refs=(f"source:{record_id}",),
        criteria_version="criteria-1", created_at=NOW, parent_record_id=parent,
    )


class UMC3ProtocolTests(unittest.TestCase):
    def test_no_records_is_n0(self):
        self.assertEqual(assess_umc3([]).level, UMCLevel.N0)

    def test_self_state_only_is_n1(self):
        result = assess_umc3([record("r1", ObservationLayer.SELF_STATE)])
        self.assertEqual(result.level, UMCLevel.N1)
        self.assertFalse(result.independent_reviewed)

    def test_linked_observation_process_is_n2(self):
        items = [
            record("r1", ObservationLayer.SELF_STATE),
            record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1"),
        ]
        self.assertEqual(assess_umc3(items).level, UMCLevel.N2)

    def test_n3_requires_external_review_of_criteria_layer(self):
        items = [
            record("r1", ObservationLayer.SELF_STATE),
            record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1"),
            record("r3", ObservationLayer.CRITERIA_REVIEW, "r2"),
        ]
        result = assess_umc3(items)
        self.assertEqual(result.level, UMCLevel.N2)
        self.assertIn("independent_review_missing", result.reasons)

    def test_independent_review_completes_functional_n3_chain(self):
        items = [
            record("r1", ObservationLayer.SELF_STATE),
            record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1"),
            record("r3", ObservationLayer.CRITERIA_REVIEW, "r2"),
        ]
        review = IndependentReview(
            "review-1", "r3", "external-auditor", ReviewFinding.INCONCLUSIVE,
            "audit:report-1", NOW,
        )
        result = assess_umc3(items, [review])
        self.assertEqual(result.level, UMCLevel.N3)
        self.assertTrue(result.independent_reviewed)
        self.assertEqual(result.chain, ("r1", "r2", "r3"))

    def test_self_review_is_not_independent(self):
        items = [
            record("r1", ObservationLayer.SELF_STATE),
            record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1"),
            record("r3", ObservationLayer.CRITERIA_REVIEW, "r2"),
        ]
        review = IndependentReview(
            "review-1", "r3", "agent-A", ReviewFinding.CONFIRMED,
            "audit:report-1", NOW,
        )
        with self.assertRaisesRegex(ValueError, "independent_reviewer_must_differ"):
            assess_umc3(items, [review])

    def test_missing_source_ref_is_rejected(self):
        bad = record("r1", ObservationLayer.SELF_STATE)
        bad = ObservationRecord(**{**bad.__dict__, "source_refs": ()})
        with self.assertRaisesRegex(ValueError, "at_least_one_nonempty_source_ref"):
            assess_umc3([bad])

    def test_naive_timestamp_is_rejected(self):
        bad = record("r1", ObservationLayer.SELF_STATE)
        bad = ObservationRecord(**{**bad.__dict__, "created_at": datetime(2026, 12, 14)})
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            assess_umc3([bad])

    def test_chain_does_not_cross_context_boundaries(self):
        root = record("r1", ObservationLayer.SELF_STATE)
        child = record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1")
        child = ObservationRecord(**{**child.__dict__, "context_id": "different-context"})
        result = assess_umc3([root, child])
        self.assertEqual(result.level, UMCLevel.N1)
        self.assertEqual(result.chain, ("r1",))

    def test_chain_does_not_accept_child_timestamp_before_parent(self):
        root = record("r1", ObservationLayer.SELF_STATE)
        child = record("r2", ObservationLayer.OBSERVATION_PROCESS, "r1")
        child = ObservationRecord(**{
            **child.__dict__,
            "created_at": NOW - timedelta(minutes=1),
        })
        result = assess_umc3([root, child])
        self.assertEqual(result.level, UMCLevel.N1)
        self.assertEqual(result.chain, ("r1",))

    def test_duplicate_record_id_is_rejected(self):
        item = record("r1", ObservationLayer.SELF_STATE)
        with self.assertRaisesRegex(ValueError, "duplicate_observation_record_id"):
            assess_umc3([item, item])

    def test_review_must_target_known_record(self):
        review = IndependentReview(
            "review-1", "missing", "external-auditor", ReviewFinding.CONFIRMED,
            "audit:report-1", NOW,
        )
        with self.assertRaisesRegex(ValueError, "review_target_not_found"):
            assess_umc3([], [review])


if __name__ == "__main__":
    unittest.main()

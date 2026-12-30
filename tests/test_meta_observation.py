import unittest

from ceunia.meta_observation import (
    EvidenceStatus, ObservationScope, SingularObservation,
    build_meta_observation,
)


def item(ident, observer, scope, status, related=()):
    return SingularObservation(
        observation_id=ident,
        observer_id=observer,
        subject_id=observer,
        scope=scope,
        statement=f"observation {ident}",
        evidence_status=status,
        evidence_refs=(f"evidence:{ident}",) if status in {EvidenceStatus.OBSERVED, EvidenceStatus.TESTED} else (),
        related_ids=related,
        occurred_at="2026-12-29T12:00:00Z",
    )


class MetaObservationTests(unittest.TestCase):
    def setUp(self):
        self.items = (
            item("o1", "singular-a", ObservationScope.SINGULAR, EvidenceStatus.OBSERVED),
            item("o2", "singular-b", ObservationScope.RELATIONAL, EvidenceStatus.TESTED, ("singular-a",)),
            item("o3", "system", ObservationScope.SYSTEMIC, EvidenceStatus.SIMULATED, ("missing-node",)),
        )

    def test_order_one_contains_only_singular_observations(self):
        report = build_meta_observation(self.items, order=1)
        self.assertEqual(report.observation_count, 1)
        self.assertEqual(report.observed_count, 1)

    def test_order_two_includes_relational_observations(self):
        report = build_meta_observation(self.items, order=2)
        self.assertEqual(report.observation_count, 2)
        self.assertEqual(report.tested_count, 1)

    def test_order_three_includes_systemic_and_preserves_evidence_classes(self):
        report = build_meta_observation(self.items, order=3)
        self.assertEqual(report.observation_count, 3)
        self.assertEqual(report.simulated_count, 1)
        self.assertEqual(report.evidence_ratio, 2 / 3)
        self.assertEqual(report.unresolved_relations, ("missing-node",))

    def test_known_singularity_coverage_is_explicit(self):
        report = build_meta_observation(self.items, order=3, known_singularity_ids=("singular-a", "singular-b", "system", "offline"))
        self.assertEqual(report.coverage_ratio, 0.75)

    def test_empty_observation_set_has_zero_coverage(self):
        report = build_meta_observation(())
        self.assertEqual(report.observation_count, 0)
        self.assertEqual(report.coverage_ratio, 0.0)
        self.assertEqual(report.evidence_ratio, 0.0)

    def test_digest_is_deterministic(self):
        self.assertEqual(
            build_meta_observation(self.items).source_digest,
            build_meta_observation(self.items).source_digest,
        )

    def test_duplicate_observation_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_observation_id"):
            build_meta_observation((self.items[0], self.items[0]))

    def test_invalid_order_rejected(self):
        with self.assertRaisesRegex(ValueError, "order_must_be_1_2_or_3"):
            build_meta_observation(self.items, order=4)


    def test_scalar_inventory_rejected(self):
        with self.assertRaisesRegex(ValueError, "known_singularity_ids_must_be_iterable_of_strings"):
            build_meta_observation(self.items, known_singularity_ids="singular-a")

    def test_malformed_inventory_rejected_before_sorting(self):
        with self.assertRaisesRegex(ValueError, "known_singularity_ids_must_be_nonempty_trimmed_strings"):
            build_meta_observation(self.items, known_singularity_ids=("singular-a", 7))

    def test_duplicate_inventory_rejected(self):
        with self.assertRaisesRegex(ValueError, "known_singularity_ids_must_be_unique"):
            build_meta_observation(self.items, known_singularity_ids=("singular-a", "singular-a"))

    def test_invalid_evidence_enum_rejected(self):
        bad = SingularObservation("x", "a", "a", ObservationScope.SINGULAR, "x", "verified", occurred_at="2026-12-29T12:00:00Z")
        with self.assertRaisesRegex(ValueError, "evidence_status_must_be_EvidenceStatus"):
            build_meta_observation((bad,))


if __name__ == "__main__":
    unittest.main()

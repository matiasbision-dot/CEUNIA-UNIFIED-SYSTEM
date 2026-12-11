import unittest

from ceunia.evolution_standard import (
    EvidenceEvent,
    calculate_ice,
    evaluate_profile,
    compare_profiles,
)


def make_event(i, dimension, score=90, *, context=None, reviewer="reviewer-a",
               kind="OBSERVED", independent=False, independent_reviewer_id=None, consent=True,
               occurred_at="2026-12-11T12:00:00Z"):
    return EvidenceEvent(
        event_id=f"event-{i}",
        occurred_at=occurred_at,
        dimension=dimension,
        score=score,
        context_id=context or f"context-{i}",
        reviewer_id=reviewer,
        source_ref=f"evidence://fixture/{i}",
        evidence_kind=kind,
        consent=consent,
        independent_review=independent,
        independent_reviewer_id=independent_reviewer_id,
    )


def full_pre_g5_events():
    events = []
    i = 0
    dimensions = (
        "observation", "operational_understanding", "memory", "learning",
        "meta_observation", "coherence", "simulation",
    )
    for dimension in dimensions:
        for context in ("a", "b", "c", "d", "e"):
            i += 1
            events.append(make_event(i, dimension, context=context))
    return events, i


class EvolutionStandardTests(unittest.TestCase):
    def test_empty_profile_starts_at_grade_zero(self):
        profile = evaluate_profile([])
        self.assertEqual(profile.grade, 0)
        self.assertEqual(profile.grade_label, "reactivo")
        self.assertFalse(profile.subjective_experience_assessed)

    def test_simulated_evidence_never_advances_grade(self):
        events = [
            make_event(i, "observation", kind="SIMULATED")
            for i in range(4)
        ]
        profile = evaluate_profile(events)
        self.assertEqual(profile.grade, 0)
        self.assertEqual(profile.excluded_events, 4)

    def test_contextual_grade_requires_multiple_events(self):
        events = [
            make_event(1, "observation", context="same"),
            make_event(2, "observation", context="same"),
            make_event(3, "operational_understanding", context="same"),
            make_event(4, "operational_understanding", context="same"),
        ]
        self.assertEqual(evaluate_profile(events).grade, 1)

    def test_grade_two_requires_three_events_and_two_contexts(self):
        events = [
            make_event(1, "observation", context="a"),
            make_event(2, "observation", context="b"),
            make_event(3, "operational_understanding", context="a"),
            make_event(4, "operational_understanding", context="b"),
        ]
        for i, dimension in enumerate(("memory", "learning"), start=5):
            events.extend([
                make_event(i, dimension, context="a"),
                make_event(i + 10, dimension, context="b"),
                make_event(i + 20, dimension, context="a"),
            ])
        self.assertEqual(evaluate_profile(events).grade, 2)

    def test_grade_five_requires_two_reviewers_and_guardrails(self):
        events, i = full_pre_g5_events()
        for dimension in ("albedrio", "risk_recognition", "reversibility"):
            for context, reviewer in (
                ("a", "reviewer-a"), ("b", "reviewer-b"),
                ("c", "reviewer-a"), ("d", "reviewer-b"),
                ("e", "reviewer-a"),
            ):
                i += 1
                events.append(make_event(
                    i, dimension, context=context, reviewer=reviewer
                ))
        self.assertEqual(evaluate_profile(events).grade, 5)

    def test_grade_six_requires_independent_review_and_coevolution(self):
        events, i = full_pre_g5_events()
        for dimension in ("albedrio", "risk_recognition", "reversibility", "coevolution"):
            for context, reviewer in (
                ("a", "reviewer-a"), ("b", "reviewer-b"),
                ("c", "reviewer-a"), ("d", "reviewer-b"),
                ("e", "reviewer-a"),
            ):
                i += 1
                events.append(make_event(
                    i, dimension, context=context, reviewer=reviewer,
                    independent=(reviewer == "reviewer-b"),
                    independent_reviewer_id=("external-reviewer" if reviewer == "reviewer-b" else None)
                ))
        self.assertEqual(evaluate_profile(events).grade, 6)


    def test_independent_review_requires_distinct_named_reviewer(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            evaluate_profile([make_event(1, "coevolution", independent=True)])
        with self.assertRaisesRegex(ValueError, "differ"):
            evaluate_profile([make_event(2, "coevolution", reviewer="same", independent=True, independent_reviewer_id="same")])

    def test_boolean_score_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_profile([make_event(1, "observation", score=True)])

    def test_consent_defaults_to_false_on_raw_event(self):
        event = EvidenceEvent(event_id="no-consent", occurred_at="2026-12-11T12:00:00Z", dimension="observation", score=90, context_id="ctx", reviewer_id="reviewer", source_ref="evidence://no-consent")
        with self.assertRaisesRegex(ValueError, "consent"):
            evaluate_profile([event])

    def test_longitudinal_comparison_reports_improvement_and_regression(self):
        baseline = evaluate_profile([make_event(1, "observation", score=70, context="a"), make_event(2, "observation", score=70, context="b"), make_event(3, "operational_understanding", score=80, context="a"), make_event(4, "operational_understanding", score=80, context="b")])
        current = evaluate_profile([make_event(11, "observation", score=90, context="a"), make_event(12, "observation", score=90, context="b"), make_event(13, "operational_understanding", score=60, context="a"), make_event(14, "operational_understanding", score=60, context="b")])
        comparison = compare_profiles(baseline, current)
        self.assertIn("observation", comparison.improved_dimensions)
        self.assertIn("operational_understanding", comparison.regressed_dimensions)
        self.assertFalse(comparison.permissions_changed)
        self.assertGreater(len(comparison.insufficient_dimensions), 0)

    def test_duplicate_event_ids_rejected(self):
        first = make_event(1, "observation")
        duplicate = make_event(1, "memory")
        with self.assertRaisesRegex(ValueError, "unique"):
            evaluate_profile([first, duplicate])

    def test_missing_consent_rejected(self):
        with self.assertRaisesRegex(ValueError, "consent"):
            evaluate_profile([make_event(1, "observation", consent=False)])

    def test_naive_timestamp_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            evaluate_profile([make_event(1, "observation", occurred_at="2026-12-11T12:00:00")])

    def test_out_of_range_and_non_finite_scores_rejected(self):
        for score in (-1, 101, float("nan"), float("inf")):
            with self.subTest(score=score):
                with self.assertRaises(ValueError):
                    evaluate_profile([make_event(1, "observation", score=score)])

    def test_ice_weighted_formula(self):
        components = {
            "coherence": 100,
            "learning": 80,
            "memory": 80,
            "risk_recognition": 60,
            "albedrio": 80,
            "traceability": 100,
            "reversibility": 100,
        }
        self.assertEqual(calculate_ice(components), 85.0)

    def test_ice_rejects_boolean_component(self):
        components = {
            "coherence": True, "learning": 80, "memory": 80,
            "risk_recognition": 60, "albedrio": 80,
            "traceability": 100, "reversibility": 100,
        }
        with self.assertRaises(ValueError):
            calculate_ice(components)

    def test_ice_requires_exact_components(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            calculate_ice({"coherence": 100})

    def test_no_grade_grants_permissions_or_consciousness_claims(self):
        profile = evaluate_profile([make_event(1, "observation")])
        self.assertFalse(profile.execution_authorized)
        self.assertFalse(profile.permissions_changed)
        self.assertFalse(profile.autonomy_changed)
        self.assertFalse(profile.subjective_experience_assessed)


if __name__ == "__main__":
    unittest.main()

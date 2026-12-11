import unittest

from ceunia.evolution_standard import (
    DIMENSIONS,
    EvidenceEvent,
    calculate_ice,
    evaluate_profile,
)


def make_event(i, dimension, score=90, *, context=None, reviewer="reviewer-a",
               kind="OBSERVED", independent=False, consent=True,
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
    )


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
            make_event(2, "operational_understanding", context="same"),
        ]
        self.assertEqual(evaluate_profile(events).grade, 1)

    def test_grade_two_requires_two_contexts_per_dimension(self):
        events = [
            make_event(1, "observation", context="a"),
            make_event(2, "operational_understanding", context="a"),
            make_event(3, "memory", context="a"),
            make_event(4, "memory", context="b"),
            make_event(5, "learning", context="a"),
            make_event(6, "learning", context="b"),
        ]
        self.assertEqual(evaluate_profile(events).grade, 2)

    def test_grade_five_requires_two_reviewers_and_guardrails(self):
        events = []
        i = 0
        for dimension in ("observation", "operational_understanding", "memory",
                          "learning", "meta_observation", "coherence", "simulation"):
            for context in ("a", "b", "c"):
                i += 1
                events.append(make_event(i, dimension, context=context))
        for dimension in ("albedrio", "risk_recognition", "reversibility"):
            for context, reviewer in (("a", "reviewer-a"), ("b", "reviewer-b"),
                                      ("c", "reviewer-a"), ("d", "reviewer-b"),
                                      ("e", "reviewer-a")):
                i += 1
                events.append(make_event(i, dimension, context=context, reviewer=reviewer))
        self.assertGreaterEqual(evaluate_profile(events).grade, 5)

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
        self.assertEqual(calculate_ice(components), 84.0)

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

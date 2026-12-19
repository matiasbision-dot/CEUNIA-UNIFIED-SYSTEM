import unittest

from ceunia.learning_continuum import (
    AssessmentStatus, EvidenceRecord, LearningContinuum, MetricDirection, assess_pair,
)
from ceunia.neogenesis_runtime import EvidenceLevel, EvolutionDecision, NeogenesisRuntime


def record(record_id, module, value, *, direction=MetricDirection.LOWER,
           level=EvidenceLevel.VERIFIED, scope="synthetic",
           domain="time_series", task_family="forecasting", protocol="potercia-v2",
           group="potercia-seeds-0-63", metric="mae", unit="error", refs=()):
    return EvidenceRecord(
        record_id=record_id, module=module, domain=domain,
        task_family=task_family, protocol=protocol, comparison_group=group,
        metric=metric, value=value, unit=unit, direction=direction,
        sample_size=32, evidence_level=level, scope=scope,
        observed_at="2026-12-14T00:00:00Z",
        evidence_refs=tuple(refs), limitations=("synthetic fixture",),
    )


class EvidenceContractTests(unittest.TestCase):
    def test_rejects_non_finite_metric(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            record("b", "core", float("nan"))

    def test_rejects_naive_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            EvidenceRecord(
                record_id="x", module="core", domain="forecast",
                task_family="series", protocol="v1", comparison_group="g1",
                metric="mae", value=1.0, unit="error", direction="lower",
                sample_size=2, evidence_level="verified", scope="synthetic",
                observed_at="2026-12-14T00:00:00",
            )


class ComparabilityTests(unittest.TestCase):
    def test_meta_signal_favorable_synthetic_is_not_promoted(self):
        result = assess_pair(record("b", "core", 0.1000),
                             record("c", "meta-potercia", 0.0996))
        self.assertEqual(result.status, AssessmentStatus.SYNTHETIC_ONLY)
        self.assertTrue(result.favorable)
        self.assertFalse(result.promotion_authorized)

    def test_cross_domain_scores_are_not_compared(self):
        result = assess_pair(
            record("b", "pacr", 0.4, domain="binary_classification",
                   task_family="concept_drift", protocol="pacr-v04",
                   group="pacr-seeds-0-31", metric="log_loss", unit="nats"),
            record("c", "potercia", 0.3),
        )
        self.assertEqual(result.status, AssessmentStatus.INCOMPARABLE)
        self.assertIsNone(result.delta)

    def test_different_cohorts_are_not_compared(self):
        result = assess_pair(
            record("b", "core", 0.1, group="seeds-0-31"),
            record("c", "candidate", 0.09, group="seeds-32-63"),
        )
        self.assertEqual(result.status, AssessmentStatus.INCOMPARABLE)
        self.assertIn("incompatible_comparison_group", result.reasons)

    def test_candidate_without_gain_is_recorded_as_negative_evidence(self):
        runtime = NeogenesisRuntime()
        continuum = LearningContinuum(runtime)
        result = continuum.evaluate(
            baseline=record("b", "core", 0.10),
            candidate=record("c", "candidate", 0.12),
            event_prefix="negative-01",
            occurred_at="2026-12-14T00:00:00Z",
            pa_decision=EvolutionDecision.WAIT,
            rationale="Candidate did not improve the metric.",
        )
        self.assertEqual(result.status, AssessmentStatus.NO_DEMONSTRATED_GAIN)
        self.assertEqual(runtime.events[0].evidence_level, EvidenceLevel.NEGATIVE.value)

    def test_negative_evidence_is_preserved(self):
        result = assess_pair(
            record("b", "core", 0.1),
            record("c", "candidate", 0.09, level=EvidenceLevel.NEGATIVE),
        )
        self.assertEqual(result.status, AssessmentStatus.NEGATIVE_RESULT)
        self.assertIn("negative_evidence_preserved", result.reasons)

    def test_provisional_evidence_holds(self):
        result = assess_pair(
            record("b", "core", 0.1),
            record("c", "candidate", 0.09, level=EvidenceLevel.PROVISIONAL),
        )
        self.assertEqual(result.status, AssessmentStatus.HOLD)

    def test_higher_is_better_direction(self):
        result = assess_pair(
            record("b", "core", 0.80, direction=MetricDirection.HIGHER,
                   metric="accuracy", unit="fraction"),
            record("c", "candidate", 0.82, direction=MetricDirection.HIGHER,
                   metric="accuracy", unit="fraction"),
        )
        self.assertEqual(result.status, AssessmentStatus.SYNTHETIC_ONLY)


class ContinuumRecordingTests(unittest.TestCase):
    def test_assessment_and_pa_are_recorded_without_execution(self):
        runtime = NeogenesisRuntime()
        continuum = LearningContinuum(runtime)
        result = continuum.evaluate(
            baseline=record("b", "core", 0.1, refs=("artifact:base",)),
            candidate=record("c", "meta", 0.099, refs=("artifact:candidate",)),
            event_prefix="test-01",
            occurred_at="2026-12-14T00:01:00Z",
            pa_decision=EvolutionDecision.WAIT,
            rationale="Promising synthetic result; wait for transfer validation.",
        )
        self.assertEqual(result.status, AssessmentStatus.SYNTHETIC_ONLY)
        self.assertEqual([e.kind for e in runtime.events], ["evaluation", "punto_albedrio"])
        self.assertTrue(runtime.verify_chain())
        self.assertFalse(result.promotion_authorized)

    def test_pa_never_executes_an_action(self):
        runtime = NeogenesisRuntime()
        LearningContinuum(runtime).evaluate(
            baseline=record("b", "core", 0.1),
            candidate=record("c", "meta", 0.09),
            event_prefix="test-02",
            occurred_at="2026-12-14T00:02:00Z",
            pa_decision=EvolutionDecision.CONTINUE,
            rationale="Continue research only.",
        )
        self.assertFalse(any(e.kind == "action_result" for e in runtime.events))


if __name__ == "__main__":
    unittest.main()

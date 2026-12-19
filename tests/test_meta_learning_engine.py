"""Unit tests for CEUNIA Meta-Learning and Meta-Transmission v1."""
import unittest

from ceunia_meta_learning.engine import (
    CONSTITUTIVE_PILLARS,
    LearningEpisode,
    MetaLearningEngine,
    PrincipleGate,
    TeachingAttempt,
)


def passing_gate():
    return PrincipleGate(
        pillars={name: True for name in CONSTITUTIVE_PILLARS},
        coherence=True,
        rationale="All constitutive principles checked for this test.",
    )


class MetaLearningEngineTests(unittest.TestCase):
    def test_learning_episode_records_delta(self):
        engine = MetaLearningEngine()
        result = engine.record_learning(LearningEpisode(
            objective="Improve retrieval accuracy",
            method="Compare retrieval strategies",
            evidence_refs=["synthetic:test-001"],
            context="controlled test",
            outcome_before=0.50,
            outcome_after=0.70,
            gate=passing_gate(),
        ))
        self.assertEqual(result["status"], "RECORDED")
        self.assertAlmostEqual(result["outcome_delta"], 0.20)
        self.assertEqual(engine.report()["learning_episode_count"], 1)

    def test_failed_principle_gate_holds_without_recording(self):
        engine = MetaLearningEngine()
        pillars = {name: True for name in CONSTITUTIVE_PILLARS}
        pillars["libertad"] = False
        gate = PrincipleGate(pillars=pillars, coherence=True)
        result = engine.record_learning(LearningEpisode(
            objective="Test a policy",
            method="A/B",
            evidence_refs=[],
            context="test",
            outcome_before=0.4,
            outcome_after=0.8,
            gate=gate,
        ))
        self.assertEqual(result["status"], "PA_HOLD")
        self.assertEqual(engine.report()["learning_episode_count"], 0)

    def test_principle_gate_rejects_truthy_non_booleans(self):
        pillars = {name: True for name in CONSTITUTIVE_PILLARS}
        pillars["libertad"] = 1
        with self.assertRaises(ValueError):
            PrincipleGate(pillars=pillars, coherence=True)
        with self.assertRaises(ValueError):
            PrincipleGate(
                pillars={name: True for name in CONSTITUTIVE_PILLARS},
                coherence="yes",
            )

    def test_teaching_dimensions_are_reported_separately(self):
        engine = MetaLearningEngine()
        result = engine.record_teaching(TeachingAttempt(
            lesson_id="lesson-1",
            learner_ref="learner-anon-1",
            pre_assessment=0.1,
            post_assessment=0.9,
            retention_assessment=0.75,
            transfer_assessment=0.72,
            teach_back_assessment=0.71,
            evidence_refs=["rubric:v1"],
            gate=passing_gate(),
        ))
        self.assertEqual(result["status"], "RECORDED")
        report = engine.report()
        self.assertEqual(report["decision"], "CANDIDATE_FOR_HUMAN_REVIEW")
        self.assertTrue(report["teach_to_teach_observed"])
        self.assertEqual(report["teaching_dimensions"]["learning_gain"]["mean"], 0.8)
        self.assertEqual(report["teaching_dimensions"]["retention"]["n"], 1)
        self.assertEqual(report["thresholds"]["learning_gain_minimum_delta"], 0.10)
        self.assertEqual(report["thresholds"]["attainment_minimum_score"], 0.70)

    def test_learning_gain_below_its_own_threshold_requires_revision(self):
        engine = MetaLearningEngine()
        engine.record_teaching(TeachingAttempt(
            lesson_id="lesson-low-gain",
            learner_ref="anon-low-gain",
            pre_assessment=0.20,
            post_assessment=0.25,
            retention_assessment=0.9,
            transfer_assessment=0.9,
            teach_back_assessment=0.9,
        ))
        self.assertEqual(engine.report()["decision"], "REVISE_TEACHING_METHOD")

    def test_missing_dimensions_hold(self):
        engine = MetaLearningEngine()
        engine.record_teaching(TeachingAttempt(
            lesson_id="lesson-2",
            learner_ref="anon-2",
            pre_assessment=0.3,
            post_assessment=0.6,
        ))
        self.assertEqual(
            engine.report()["decision"],
            "PA_HOLD_INSUFFICIENT_EVIDENCE",
        )

    def test_scores_are_bounded(self):
        with self.assertRaises(ValueError):
            TeachingAttempt(
                lesson_id="lesson-3",
                learner_ref="anon-3",
                pre_assessment=0.2,
                post_assessment=1.2,
            )

    def test_thresholds_are_bounded(self):
        with self.assertRaises(ValueError):
            MetaLearningEngine(learning_gain_threshold=1.1)
        with self.assertRaises(ValueError):
            MetaLearningEngine(attainment_threshold=True)

    def test_timestamp_requires_timezone(self):
        with self.assertRaises(ValueError):
            LearningEpisode(
                objective="x", method="y", evidence_refs=[], context="z",
                outcome_before=0.1, outcome_after=0.2,
                timestamp="2026-12-18T12:00:00",
            )


if __name__ == "__main__":
    unittest.main()

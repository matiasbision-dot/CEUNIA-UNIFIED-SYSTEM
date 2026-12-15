"""Tests for CEUNIA MEIC Ω bounded autonomy."""
import unittest
from datetime import datetime, timezone

from core.meta_autonomy import (
    ActionKind, Alternative, DecisionPolicy, DecisionStatus, ObservationFrame,
    SelfModel, evaluate_trajectories,
)


def frame():
    return ObservationFrame(
        subject="workflow",
        observed_state="stable",
        observer_method="instrumented_state_review",
        observer_assumptions=("signals_are_current",),
        self_model=SelfModel("ceunia-core", "0.1", "improve contextual outcomes", "stable", ("no subjective-state inference",), 0.8),
        meta_observation="reviewed how the state was measured and which assumptions shaped it",
        context="controlled test",
    )


def alt(key, action, coherence, benefit, stakeholders, risk=0.1, uncertainty=0.1, **kwargs):
    return Alternative(key, action, "test rationale", coherence, benefit, stakeholders,
                       risk, uncertainty, **kwargs)


class MetaAutonomyTests(unittest.TestCase):
    def test_third_order_selects_materially_better_contextual_path(self):
        result = evaluate_trajectories(
            frame(),
            [alt("keep", ActionKind.CONTINUE, .6, .5, .5),
             alt("improve", ActionKind.OPTIMIZE, .9, .9, .9)],
            current_alternative_id="keep",
            now=datetime(2026, 12, 15, tzinfo=timezone.utc),
        )
        self.assertEqual(result.status, DecisionStatus.SELECTED.value)
        self.assertEqual(result.selected_alternative, "improve")
        self.assertEqual(len(result.record_hash), 64)

    def test_retain_current_when_no_material_gain(self):
        result = evaluate_trajectories(
            frame(),
            [alt("keep", ActionKind.CONTINUE, .8, .8, .8),
             alt("other", ActionKind.REORIENT, .79, .8, .8)],
            current_alternative_id="keep",
        )
        self.assertEqual(result.selected_alternative, "keep")

    def test_external_or_irreversible_action_requires_review(self):
        result = evaluate_trajectories(
            frame(),
            [alt("keep", ActionKind.CONTINUE, .6, .5, .5),
             alt("external", ActionKind.DELEGATE, .95, .95, .95,
                 external_effect=True)],
            current_alternative_id="keep",
        )
        self.assertEqual(result.status, DecisionStatus.HUMAN_REVIEW.value)
        self.assertTrue(result.human_authorization_required)

    def test_high_risk_requires_review_even_if_score_is_high(self):
        result = evaluate_trajectories(
            frame(),
            [alt("keep", ActionKind.CONTINUE, .6, .5, .5),
             alt("risky", ActionKind.REORIENT, .99, .99, .99, risk=.9)],
            current_alternative_id="keep",
        )
        self.assertEqual(result.status, DecisionStatus.HUMAN_REVIEW.value)

    def test_third_order_requires_explicit_self_model(self):
        weak = ObservationFrame("workflow", "stable", "sensor", (), frame().self_model,
                                " ", "test")
        with self.assertRaises(ValueError):
            # Empty meta-observation is rejected at frame construction.
            evaluate_trajectories(weak, [alt("keep", ActionKind.CONTINUE, .5, .5, .5)],
                                 current_alternative_id="keep")

    def test_invalid_weights_rejected(self):
        with self.assertRaises(ValueError):
            DecisionPolicy(.5, .5, .5, .1, .1)

    def test_duplicate_alternatives_rejected(self):
        item = alt("same", ActionKind.CONTINUE, .5, .5, .5)
        with self.assertRaises(ValueError):
            evaluate_trajectories(frame(), [item, item], current_alternative_id="same")


if __name__ == "__main__":
    unittest.main()

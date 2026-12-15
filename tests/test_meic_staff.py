"""Integration tests for the MEIC Ω executive staff."""
import unittest
from datetime import datetime, timezone

from core.memory import CEUNIAMemory
from core.meta_autonomy import ActionKind, Alternative, DecisionStatus, SelfModel
from core.meta_observer import CEUNIAMetaObserver
from core.meic_staff import MEICStaff


class MEICStaffTests(unittest.TestCase):
    def setUp(self):
        self.memory = CEUNIAMemory()
        self.observer = CEUNIAMetaObserver()
        self.staff = MEICStaff(observer=self.observer, memory=self.memory)
        self.model = SelfModel(
            "ceunia-core", "0.1", "improve contextual outcomes", "stable",
            ("no subjective-experience claim",), 0.8,
        )
        self.alternatives = [
            Alternative("keep", ActionKind.CONTINUE, "retain current path",
                        .6, .5, .5, .1, .1),
            Alternative("improve", ActionKind.OPTIMIZE, "improve contextual outcome",
                        .9, .9, .9, .1, .1),
        ]

    def assess(self):
        return self.staff.assess(
            subject="workflow",
            observed_state="stable",
            observer_method="instrumented_state_review",
            observer_assumptions=("signals_are_current",),
            self_model=self.model,
            meta_observation="reviewed observation method, assumptions, and self-model limits",
            context="controlled integration test",
            alternatives=self.alternatives,
            current_alternative_id="keep",
            now=datetime(2026, 12, 15, tzinfo=timezone.utc),
        )

    def test_staff_composes_observer_decider_and_memory(self):
        result = self.assess()
        self.assertEqual(result.decision.selected_alternative, "improve")
        self.assertEqual(result.decision.observation_order, "third_order")
        self.assertTrue(result.persisted)
        self.assertEqual(len(self.observer.history()), 1)
        self.assertEqual(len(self.memory.retrieve_all()), 1)

    def test_staff_never_executes_decisions(self):
        result = self.assess()
        self.assertFalse(result.execution_performed)
        self.assertFalse(self.memory.last()["execution_performed"])

    def test_external_effect_is_escalated_and_recorded(self):
        self.alternatives[1] = Alternative(
            "external", ActionKind.DELEGATE, "external action", .99, .99, .99,
            .1, .1, external_effect=True,
        )
        result = self.assess()
        self.assertEqual(result.decision.status, DecisionStatus.HUMAN_REVIEW.value)
        self.assertTrue(result.decision.human_authorization_required)


if __name__ == "__main__":
    unittest.main()

"""Integration tests for recursive observation -> MEIC PA -> CER."""
import unittest
from datetime import datetime, timezone

from core.memory import CEUNIAMemory
from core.meic_staff import MEICStaff
from core.meta_autonomy import ActionKind, Alternative, SelfModel
from core.recursive_meta_observer import RecursiveMetaObserver
from core.recursive_evolution_bridge import RecursiveEvolutionBridge


class RecursiveEvolutionBridgeTests(unittest.TestCase):
    def setUp(self):
        self.memory = CEUNIAMemory()
        self.observer = RecursiveMetaObserver(memory=self.memory)
        self.meic = MEICStaff(memory=self.memory)
        self.bridge = RecursiveEvolutionBridge(
            observer=self.observer, meic=self.meic, memory=self.memory
        )
        self.model = SelfModel(
            system_id="CEUNIA", architecture_version="test",
            current_objective="evaluate safely", current_state="review",
            known_limitations=("test fixture",), model_confidence=0.8,
        )
        self.alternatives = (
            Alternative("maintain", ActionKind.CONTINUE, "keep current scope",
                        .8, .7, .8, .1, .1),
            Alternative("external", ActionKind.MODIFY, "high-benefit external irreversible change",
                        .99, .99, .99, .2, .2, external_effect=True, irreversible=True),
        )

    def test_bridge_requires_one_shared_memory_for_all_layers(self):
        with self.assertRaisesRegex(ValueError, "observer_memory_must_match_bridge_memory"):
            RecursiveEvolutionBridge(
                observer=RecursiveMetaObserver(), meic=self.meic, memory=self.memory
            )
        other_meic = MEICStaff(memory=CEUNIAMemory())
        with self.assertRaisesRegex(ValueError, "meic_memory_must_match_bridge_memory"):
            RecursiveEvolutionBridge(
                observer=self.observer, meic=other_meic, memory=self.memory
            )

    def test_links_three_orders_to_pa_decision_and_cer(self):
        result = self.bridge.assess_cycle(
            subject="test workflow", observed_state="unexpected outcome",
            observer_method="compare evidence", observer_assumptions=("sample is limited",),
            meta_observation="reviewed method and assumptions",
            self_model_description="bounded test observer",
            system_model=self.model, context="sandbox only",
            alternatives=self.alternatives, current_alternative_id="maintain",
            now=datetime(2026, 12, 16, tzinfo=timezone.utc),
        )
        self.assertEqual([x["depth"] for x in result["observation_chain"]], [1, 2, 3])
        self.assertTrue(self.observer.verify_chain())
        self.assertEqual(result["assessment"].execution_performed, False)
        self.assertFalse(result["execution_performed"])
        self.assertEqual(result["cer"]["schema"], "CEUNIA-RECURSIVE-EVOLUTION-CER-1.0")
        self.assertEqual(len(result["cer"]["cer_sha256"]), 64)
        self.assertTrue(any(x.get("record_type") == "recursive_evolution_cer"
                            for x in self.memory.retrieve_all()))

    def test_external_irreversible_option_routes_to_human_review(self):
        result = self.bridge.assess_cycle(
            subject="external action", observed_state="requires review",
            observer_method="risk assessment", observer_assumptions=("impact uncertain",),
            meta_observation="reviewed uncertainty and consequences",
            self_model_description="bounded observer",
            system_model=self.model, context="production proposal",
            alternatives=self.alternatives, current_alternative_id="maintain",
            now=datetime(2026, 12, 16, tzinfo=timezone.utc),
        )
        self.assertEqual(
            getattr(result["assessment"].decision.status, "value", result["assessment"].decision.status),
            "human_review",
        )
        self.assertFalse(result["execution_performed"])
        self.assertTrue(result["cer"]["human_review_required"])


if __name__ == "__main__":
    unittest.main()

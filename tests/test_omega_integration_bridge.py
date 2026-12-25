"""Contract tests for the CEUNIA Ω integration bridge."""
import unittest

from ceunia.integration.recursive_living_memory import append_episode
from ceunia.integration.omega_integration_bridge import CEUNIAOmegaIntegrationBridge
from core.memory import CEUNIAMemory
from core.meic_staff import MEICStaff
from core.meta_autonomy import ActionKind, Alternative, SelfModel
from core.recursive_evolution_bridge import RecursiveEvolutionBridge
from core.recursive_meta_observer import RecursiveMetaObserver
from ceunia.metacode.evolution import sha256_json


def cycle(node_count=2):
    identity = {
        "schema": "ceunia.temporal-opportunity-cycle.v1",
        "past": {"source_commit": "b" * 40, "snapshot_sha256": "c" * 64},
        "present": {"node_count": node_count, "accepted_edge_count": 0},
        "future": [{"proposal_id": "p1", "affinity": 0.8, "evidence_refs": ["e1"]}],
        "events": [],
    }
    digest = sha256_json(identity)
    return {
        **identity,
        "cycle_id": "temporal-cycle-" + digest[:20],
        "cycle_sha256": digest,
        "governance": {"graph_mutated": False, "proposals_promoted": False,
                       "external_actions_executed": False},
    }


class OmegaIntegrationBridgeTests(unittest.TestCase):
    def setUp(self):
        self.store = CEUNIAMemory()
        self.bridge = CEUNIAOmegaIntegrationBridge(memory_store=self.store)
        self.cycle = cycle()
        self.living_memory = append_episode(
            None, self.cycle, observed_at_utc="2026-12-20T12:00:00Z"
        )
        self.episode_id = self.living_memory["episodes"][0]["episode_id"]

    def cer(self):
        shared = CEUNIAMemory()
        observer = RecursiveMetaObserver(memory=shared)
        staff = MEICStaff(memory=shared)
        engine = RecursiveEvolutionBridge(observer=observer, meic=staff, memory=shared)
        result = engine.assess_cycle(
            subject="cycle review", observed_state="candidate opportunity",
            observer_method="inspect cycle evidence",
            observer_assumptions=("snapshot is bounded",),
            meta_observation="reviewed observation limits",
            self_model_description="bounded integration test observer",
            system_model=SelfModel(
                "CEUNIA", "test", "safe evaluation", "review",
                ("no execution",), 0.8,
            ),
            context="offline contract test",
            alternatives=(
                Alternative("continue", ActionKind.CONTINUE, "retain current path",
                            0.7, 0.7, 0.7, 0.1, 0.1),
            ),
            current_alternative_id="continue",
        )
        return result["cer"]

    def test_links_existing_memory_and_cer_without_authorizing_or_executing(self):
        result = self.bridge.link_assessment(
            cycle=self.cycle, living_memory=self.living_memory,
            episode_id=self.episode_id, cer=self.cer(),
        )
        self.assertEqual(result["schema"], "CEUNIA-OMEGA-INTEGRATION-LINK-1.0")
        self.assertFalse(result["authorized"])
        self.assertFalse(result["execution_performed"])
        self.assertTrue(result["link_sha256"])
        self.assertEqual(
            self.store.last()["record_type"], "ceunia_omega_integration_link"
        )

    def test_rejects_memory_tampering(self):
        import copy
        tampered = copy.deepcopy(self.living_memory)
        tampered["episodes"][0]["cycle_id"] = "tampered"
        with self.assertRaisesRegex(ValueError, "memory_integrity_check_failed"):
            self.bridge.link_assessment(
                cycle=self.cycle, living_memory=tampered,
                episode_id=self.episode_id, cer=self.cer(),
            )

    def test_rejects_temporal_cycle_tampering(self):
        import copy
        tampered = copy.deepcopy(self.cycle)
        tampered["future"][0]["affinity"] = 0.01
        with self.assertRaisesRegex(ValueError, "temporal_cycle_integrity_check_failed"):
            self.bridge.link_assessment(
                cycle=tampered, living_memory=self.living_memory,
                episode_id=self.episode_id, cer=self.cer(),
            )

    def test_rejects_episode_cycle_mismatch(self):
        altered = cycle(node_count=3)
        with self.assertRaisesRegex(ValueError, "episode_cycle_id_mismatch"):
            self.bridge.link_assessment(
                cycle=altered, living_memory=self.living_memory,
                episode_id=self.episode_id, cer=self.cer(),
            )

    def test_rejects_cer_tampering(self):
        cer = self.cer()
        cer["execution_performed"] = True
        with self.assertRaisesRegex(ValueError, "recursive_cer_integrity_check_failed"):
            self.bridge.link_assessment(
                cycle=self.cycle, living_memory=self.living_memory,
                episode_id=self.episode_id, cer=cer,
            )


if __name__ == "__main__":
    unittest.main()

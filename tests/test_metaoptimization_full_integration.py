"""End-to-end composition test for CEUNIA's existing meta-optimization layers.

This test joins the capability router, recursive meta-observer, MEIC/Punto
Albedrío, local memory and CER bridge. It validates recommendation and
traceability only; it must never execute an action or grant permissions.
"""
import unittest
from datetime import datetime, timezone

from ceunia.integration.universal_capability_contract import (
    Capability,
    PARecommendation,
    Task,
    recommend_route,
)
from core.memory import CEUNIAMemory
from core.meta_autonomy import ActionKind, Alternative, SelfModel
from core.meic_staff import MEICStaff
from core.recursive_evolution_bridge import RecursiveEvolutionBridge
from core.recursive_meta_observer import RecursiveMetaObserver


NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


class MetaOptimizationFullIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.memory = CEUNIAMemory()
        self.observer = RecursiveMetaObserver(
            max_depth=3, memory=self.memory, clock=lambda: NOW
        )
        self.meic = MEICStaff(memory=self.memory)
        self.bridge = RecursiveEvolutionBridge(
            observer=self.observer, meic=self.meic, memory=self.memory
        )

    def test_router_metaobserver_pa_memory_and_cer_compose(self):
        task = Task(
            task_id="metaoptimization-full-001",
            domain="system_optimization",
            required_skills=frozenset({"observe", "evaluate", "trace"}),
            required_scope="read_local_state",
            max_cost_units=3,
            max_latency_ms=3000,
        )
        capability = Capability(
            capability_id="ceunia-meta-stack",
            provider_id="ceunia-core",
            domains=frozenset({"system_optimization"}),
            skills=frozenset({"observe", "evaluate", "trace"}),
            quality=0.9,
            reliability=0.9,
            cost_units=1,
            latency_ms=500,
            evidence_count=12,
            authorized_scopes=frozenset({"read_local_state"}),
        )
        route = recommend_route(task, [capability])
        self.assertEqual(route.recommendation, PARecommendation.CONTINUE)
        self.assertEqual(route.selected_capability_id, "ceunia-meta-stack")
        self.assertFalse(route.execution_authorized)

        system_model = SelfModel(
            "ceunia-core",
            "main-b120c854",
            "improve system coherence and measurable outcomes",
            "controlled integration test",
            ("local memory is not durable production storage",),
            0.8,
        )
        alternatives = (
            Alternative(
                "retain",
                ActionKind.CONTINUE,
                "retain the current system path",
                0.6, 0.6, 0.6, 0.1, 0.1,
            ),
            Alternative(
                "optimize",
                ActionKind.OPTIMIZE,
                "apply a reversible, locally testable optimization",
                0.9, 0.9, 0.9, 0.1, 0.1,
            ),
        )
        result = self.bridge.assess_cycle(
            subject="CEUNIA meta-optimization stack",
            observed_state="router and reflective decision components available",
            observer_method="inspect_capability_and_decision_contracts",
            observer_assumptions=("declared capability evidence is current",),
            meta_observation="reviewed the observation method and its assumptions",
            self_model_description="bounded operational model; not subjective experience",
            system_model=system_model,
            context="synthetic local integration test",
            alternatives=alternatives,
            current_alternative_id="retain",
            human_authorized=False,
            now=NOW,
        )

        self.assertEqual(
            [event["depth"] for event in result["observation_chain"]],
            [1, 2, 3],
        )
        self.assertTrue(self.observer.verify_chain())
        self.assertEqual(
            result["assessment"].decision.selected_alternative, "optimize"
        )
        self.assertTrue(result["cer"]["cer_sha256"])
        self.assertFalse(result["execution_performed"])
        self.assertFalse(result["assessment"].execution_performed)
        self.assertEqual(
            sum(r.get("record_type") == "recursive_evolution_cer"
                for r in self.memory.retrieve_all()),
            1,
        )

    def test_external_effect_stays_under_human_review(self):
        system_model = SelfModel(
            "ceunia-core", "test", "protect human control", "review",
            ("external execution is not enabled",), 0.8,
        )
        alternatives = (
            Alternative(
                "retain", ActionKind.CONTINUE, "retain", 0.6, 0.6, 0.6, 0.1, 0.1
            ),
            Alternative(
                "external", ActionKind.DELEGATE, "external side effect",
                0.99, 0.99, 0.99, 0.1, 0.1,
                external_effect=True,
            ),
        )
        result = self.bridge.assess_cycle(
            subject="external action boundary",
            observed_state="an external action was proposed",
            observer_method="inspect_side_effect_boundary",
            observer_assumptions=("external effects require approval",),
            meta_observation="reviewed whether the decision method preserves approval boundaries",
            self_model_description="bounded observer",
            system_model=system_model,
            context="synthetic safety test",
            alternatives=alternatives,
            current_alternative_id="retain",
            human_authorized=False,
            now=NOW,
        )
        self.assertEqual(result["assessment"].decision.status, "human_review")
        self.assertTrue(result["assessment"].decision.human_authorization_required)
        self.assertFalse(result["execution_performed"])


if __name__ == "__main__":
    unittest.main()

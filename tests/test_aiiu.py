import os
import tempfile
import unittest
from dataclasses import replace

from ceunia.aiiu import AIIURegistry, LearningContribution
from ceunia.neogenesis_runtime import EvidenceLevel, NeogenesisRuntime
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.metacode.evolution import sha256_json


def contribution(learning_id, producer, *, scope="local", related=(),
                 evidence=EvidenceLevel.VERIFIED):
    return LearningContribution(
        learning_id=learning_id,
        producer_id=producer,
        producer_scope=f"specialty:{producer}",
        influence_scope=scope,
        claim=f"Finding from {producer}",
        status="candidate",
        evidence_level=evidence,
        occurred_at="2026-12-29T10:00:00Z",
        evidence_refs=(f"artifact:{learning_id}",),
        related_learning_ids=tuple(related),
        limitations=("requires independent review",),
    )


class AIIUContractTests(unittest.TestCase):
    def test_register_is_idempotent_for_identical_content(self):
        registry = AIIURegistry()
        item = contribution("l-1", "model-a")
        first = registry.register(item)
        self.assertEqual(first, registry.register(item))
        self.assertEqual(len(registry.contributions), 1)

    def test_duplicate_id_with_different_content_is_rejected(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a"))
        with self.assertRaisesRegex(ValueError, "collision"):
            registry.register(contribution("l-1", "model-b"))

    def test_unknown_relationship_is_rejected(self):
        registry = AIIURegistry()
        with self.assertRaisesRegex(ValueError, "not_registered"):
            registry.register(contribution("l-1", "model-a", related=("missing",)))

    def test_integration_requires_distinct_producers(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-a"))
        with self.assertRaisesRegex(ValueError, "distinct_producers"):
            registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")

    def test_cross_scope_requires_human_review_and_never_grants_authority(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a", scope="local"))
        registry.register(contribution("l-2", "model-b", scope="system"))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        self.assertTrue(result.requires_human_review)
        self.assertEqual(result.authorization, "not_granted")
        self.assertEqual(result.execution, "not_executed")

    def test_related_learning_edges_are_preserved(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-b", related=("l-1",)))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        self.assertEqual(result.relationship_count, 1)

    def test_provisional_input_cannot_be_upgraded_by_integration(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a", evidence=EvidenceLevel.PROVISIONAL))
        registry.register(contribution("l-2", "model-b", evidence=EvidenceLevel.VERIFIED))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        self.assertEqual(result.evidence_level, EvidenceLevel.PROVISIONAL.value)

    def test_negative_evidence_is_preserved(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a", evidence=EvidenceLevel.NEGATIVE))
        registry.register(contribution("l-2", "model-b"))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        self.assertEqual(result.evidence_level, EvidenceLevel.NEGATIVE.value)

    def test_runtime_event_is_append_only_and_chain_verified(self):
        runtime = NeogenesisRuntime()
        registry = AIIURegistry(runtime)
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-b"))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        self.assertEqual(len(runtime.events), 3)
        self.assertEqual(
            [event.kind for event in runtime.events],
            ["observation", "observation", "evaluation"],
        )
        self.assertEqual(runtime.events[2].event_id, result.integration_id)
        self.assertTrue(registry.verify())
        self.assertEqual(runtime.events[2].kind, "evaluation")

    def test_integration_is_idempotent(self):
        runtime = NeogenesisRuntime()
        registry = AIIURegistry(runtime)
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-b"))
        first = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        second = registry.integrate(("l-2", "l-1"), occurred_at="2026-12-29T10:01:00Z")
        self.assertEqual(first, second)
        self.assertEqual(len(runtime.events), 3)
        self.assertEqual(
            sum(event.kind == "evaluation" for event in runtime.events), 1
        )

    def test_replay_with_new_timestamp_does_not_duplicate_integration(self):
        runtime = NeogenesisRuntime()
        registry = AIIURegistry(runtime)
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-b"))
        first = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        second = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:02:00Z")
        self.assertEqual(first, second)
        self.assertEqual(len(runtime.events), 3)
        self.assertEqual(
            sum(event.kind == "evaluation" for event in runtime.events), 1
        )

    def test_metacode_cer_bundle_is_content_addressed_and_non_authorizing(self):
        registry = AIIURegistry()
        registry.register(contribution('l-1', 'model-a'))
        registry.register(contribution('l-2', 'model-b'))
        registry.integrate(('l-1', 'l-2'), occurred_at='2026-12-29T10:01:00Z')
        bundle = registry.build_cer_bundle(code_version='test', environment='unittest')
        content = {key: value for key, value in bundle.items() if key != 'bundle_sha256'}
        self.assertEqual(bundle['bundle_sha256'], sha256_json(content))
        self.assertFalse(bundle['governance']['source_truth_independently_validated'])
        self.assertFalse(bundle['governance']['interoperability_grants_authority'])
        self.assertEqual(len(bundle['contributions']), 2)

    def test_living_memory_persistence_restores_contributions_and_integrations(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'aiiu.sqlite3')
            ledger = VerifiableMemory(path)
            registry = AIIURegistry(memory_engine=LivingMemoryEngine(ledger))
            registry.register(contribution('l-1', 'model-a'))
            registry.register(contribution('l-2', 'model-b'))
            first = registry.integrate(('l-1', 'l-2'), occurred_at='2026-12-29T10:01:00Z')
            self.assertTrue(ledger.verify()['valid'])
            head = registry.runtime.head_hash
            ledger.close()
            ledger2 = VerifiableMemory(path)
            restored = AIIURegistry(memory_engine=LivingMemoryEngine(ledger2))
            self.assertEqual(len(restored.contributions), 2)
            self.assertEqual(len(restored.integrations), 1)
            self.assertEqual(restored.runtime.head_hash, head)
            self.assertTrue(restored.verify())
            self.assertEqual(restored.integrations[0].integration_id, first.integration_id)
            bundle = restored.build_cer_bundle(code_version='restart', environment='unittest')
            self.assertEqual(len(bundle['contributions']), 2)
            ledger2.close()

    def test_generator_provenance_fields_are_materialized_once(self):
        item = LearningContribution(
            learning_id="generator-1", producer_id="model-a",
            producer_scope="specialty:a", influence_scope="local",
            claim="generator-backed contribution", status="candidate",
            evidence_level=EvidenceLevel.PROVISIONAL,
            occurred_at="2026-12-29T10:00:00Z",
            evidence_refs=(value for value in ("artifact:1", "artifact:2")),
            related_learning_ids=iter(()),
            limitations=(value for value in ("independent review",)),
        )
        record = item.normalized()
        self.assertEqual(record["evidence_refs"], ["artifact:1", "artifact:2"])
        self.assertEqual(record["limitations"], ["independent review"])

    def test_registry_verification_detects_inconsistent_integration_summary(self):
        registry = AIIURegistry()
        registry.register(contribution("l-1", "model-a"))
        registry.register(contribution("l-2", "model-b", related=("l-1",)))
        result = registry.integrate(("l-1", "l-2"), occurred_at="2026-12-29T10:01:00Z")
        registry._integrations[result.integration_id] = replace(
            result, relationship_count=result.relationship_count + 1
        )
        self.assertFalse(registry.verify())

    def test_runtime_sink_failure_blocks_contribution_registration(self):
        def fail_sink(event, sequence):
            raise OSError('ledger unavailable')
        runtime = NeogenesisRuntime(event_sink=fail_sink)
        registry = AIIURegistry(runtime)
        with self.assertRaisesRegex(OSError, 'ledger unavailable'):
            registry.register(contribution('l-1', 'model-a'))
        self.assertEqual(registry.contributions, ())
        self.assertEqual(runtime.events, ())
    def test_invalid_learning_id_collection_is_rejected(self):
        registry = AIIURegistry()
        with self.assertRaisesRegex(ValueError, "nonempty_strings"):
            registry.integrate(("l-1", {}), occurred_at="2026-12-29T10:01:00Z")
        with self.assertRaisesRegex(ValueError, "iterable"):
            registry.integrate("l-1", occurred_at="2026-12-29T10:01:00Z")
        with self.assertRaisesRegex(ValueError, "timezone"):
            registry.register(LearningContribution(
                learning_id="x", producer_id="a", producer_scope="a",
                influence_scope="local", claim="claim", status="candidate",
                evidence_level="unknown", occurred_at="2026-12-29T10:00:00",
            ))


if __name__ == "__main__":
    unittest.main()

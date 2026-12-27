import os
import tempfile
import unittest

from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_engine import NeogenesisEngine, NeogenesisObservation
from ceunia.omega12_verifiable_memory import VerifiableMemory


def add_candidate(engine, prefix, entities, start_second, minute=1):
    for offset, context in enumerate(("catalog-a", "catalog-b", "catalog-c")):
        second = start_second + offset
        engine.ingest(NeogenesisObservation(
            event_id=f"{prefix}-{offset}",
            occurred_at=f"2026-12-26T20:{minute:02d}:{second:02d}+00:00",
            entity_ids=entities,
            relation_type="co_creation",
            context_id=f"{prefix}-{context}",
            outcome="shared_artifact",
            evidence_ref=f"artifact:{prefix}:{offset}",
            consented_entity_ids=entities,
            provenance="observed",
        ))
    return engine.assess(
        occurred_at=f"2026-12-26T20:{minute + 1:02d}:{start_second:02d}+00:00"
    )[0]


class NeogenesisCatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "ceunia.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)
        self.engine = NeogenesisEngine(memory_engine=self.memory)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def candidate_memory_id(self):
        add_candidate(self.engine, "candidate-one", ("agent-a", "agent-b"), 1)
        candidates = self.engine.list_candidates(statuses=("candidate",))
        self.assertEqual(len(candidates), 1)
        return candidates[0]["memory_id"], candidates[0]["content"]

    def approve(self, memory_id):
        return self.engine.review_candidate(
            memory_id,
            reviewer="reviewer-omega",
            decision="approve",
            rationale="Reviewed evidence and approved this candidate for explicit adoption.",
            evidence_refs=("review-proof:1",),
        )

    def test_startup_fails_closed_on_corrupt_approved_catalog(self):
        corrupted = self.memory.store(
            content="not-json",
            memory_type="fact",
            source="CEUNIA_NEOGENESIS_REFERENCE_CATALOG",
            confidence=1.0,
            tags=("neogenesis_omega3", "reference_catalog"),
            evidence_refs=(),
            status="observed",
            context="Corruption injection for fail-closed startup test.",
        )
        self.memory.evaluate(
            corrupted["memory_id"],
            reviewer="reviewer-omega",
            decision="approve",
            rationale="Approve the deliberately corrupted record to test fail-closed startup.",
        )
        with self.assertRaisesRegex(RuntimeError, "invalid_neogenesis_reference_catalog_payload"):
            NeogenesisEngine(memory_engine=self.memory)

    def test_candidate_cannot_enter_catalog_before_review(self):
        memory_id, _ = self.candidate_memory_id()
        with self.assertRaisesRegex(ValueError, "candidate_must_be_approved_before_adoption"):
            self.engine.adopt_candidate(
                memory_id,
                reviewer="reviewer-omega",
                rationale="Premature adoption must fail.",
                occurred_at="2026-12-26T20:03:00+00:00",
            )
        self.assertEqual(self.engine.reference_patterns, frozenset())

    def test_approved_candidate_creates_versioned_catalog_and_reloads(self):
        memory_id, candidate_content = self.candidate_memory_id()
        self.approve(memory_id)
        import json
        candidate_pattern = json.loads(candidate_content)["pattern_key"]
        self.assertNotIn(candidate_pattern, self.engine.reference_patterns)
        result = self.engine.adopt_candidate(
            memory_id,
            reviewer="reviewer-omega",
            rationale="Explicitly adopted after review.",
            occurred_at="2026-12-26T20:03:00+00:00",
            evidence_refs=("adoption-proof:1",),
        )
        self.assertEqual(result["version"], 1)
        self.assertIn(result["pattern_key"], self.engine.reference_patterns)
        self.assertEqual(self.memory.get(result["catalog_memory_id"])["status"], "approved")
        self.assertTrue(self.engine.verify_integrity()["valid"])
        self.ledger.close()

        ledger2 = VerifiableMemory(self.path)
        memory2 = LivingMemoryEngine(ledger2)
        restored = NeogenesisEngine(memory_engine=memory2)
        self.assertIn(result["pattern_key"], restored.reference_patterns)
        catalogs = restored.list_reference_catalog(statuses=("approved",))
        self.assertEqual(len(catalogs), 1)
        ledger2.close()
        self.ledger = VerifiableMemory(self.path)

    def test_first_catalog_version_preserves_configured_baseline_patterns(self):
        self.engine = NeogenesisEngine(
            memory_engine=self.memory,
            reference_patterns=("baseline-pattern-omega",),
        )
        memory_id, candidate_content = self.candidate_memory_id()
        self.approve(memory_id)
        import json
        candidate_pattern = json.loads(candidate_content)["pattern_key"]
        result = self.engine.adopt_candidate(
            memory_id,
            reviewer="reviewer-omega",
            rationale="Preserve the configured historical reference baseline.",
            occurred_at="2026-12-26T20:03:00+00:00",
        )
        self.assertEqual(set(result["pattern_keys"]),
                         {"baseline-pattern-omega", candidate_pattern})
        self.ledger.close()
        ledger2 = VerifiableMemory(self.path)
        memory2 = LivingMemoryEngine(ledger2)
        restored = NeogenesisEngine(memory_engine=memory2)
        self.assertIn("baseline-pattern-omega", restored.reference_patterns)
        self.assertIn(candidate_pattern, restored.reference_patterns)
        ledger2.close()
        self.ledger = VerifiableMemory(self.path)

    def test_adoption_is_idempotent(self):
        memory_id, _ = self.candidate_memory_id()
        self.approve(memory_id)
        first = self.engine.adopt_candidate(
            memory_id, reviewer="reviewer-omega",
            rationale="Adopt once.", occurred_at="2026-12-26T20:03:00+00:00",
        )
        event_count = len(self.engine.runtime.events)
        catalog_count = len(self.engine.list_reference_catalog(statuses=("approved",)))
        second = self.engine.adopt_candidate(
            memory_id, reviewer="reviewer-omega",
            rationale="Repeated call.", occurred_at="2026-12-26T20:04:00+00:00",
        )
        self.assertTrue(second["already_adopted"])
        self.assertEqual(second["version"], first["version"])
        self.assertEqual(len(self.engine.runtime.events), event_count)
        self.assertEqual(len(self.engine.list_reference_catalog(statuses=("approved",))), catalog_count)

    def test_catalog_versions_increment_and_preserve_prior_patterns(self):
        first_id, _ = self.candidate_memory_id()
        self.approve(first_id)
        first = self.engine.adopt_candidate(
            first_id, reviewer="reviewer-omega",
            rationale="Adopt first pattern.", occurred_at="2026-12-26T20:03:00+00:00",
        )
        add_candidate(self.engine, "candidate-two", ("agent-c", "agent-d"), 10, minute=5)
        candidates = self.engine.list_candidates(statuses=("candidate",))
        second_id = next(item["memory_id"] for item in candidates
                         if item["memory_id"] != first_id)
        self.approve(second_id)
        second = self.engine.adopt_candidate(
            second_id, reviewer="reviewer-omega",
            rationale="Adopt second pattern.", occurred_at="2026-12-26T20:07:00+00:00",
        )
        self.assertEqual(second["version"], 2)
        self.assertEqual(set(second["pattern_keys"]),
                         {first["pattern_key"], second["pattern_key"]})
        self.assertEqual(len(self.engine.list_reference_catalog(statuses=("approved",))), 2)
        event_count = len(self.engine.runtime.events)
        repeated_first = self.engine.adopt_candidate(
            first_id, reviewer="reviewer-omega",
            rationale="Repeat the first adoption after version two exists.",
            occurred_at="2026-12-26T20:08:00+00:00",
        )
        self.assertTrue(repeated_first["already_adopted"])
        self.assertEqual(repeated_first["version"], 1)
        self.assertEqual(len(self.engine.runtime.events), event_count)


if __name__ == "__main__":
    unittest.main()

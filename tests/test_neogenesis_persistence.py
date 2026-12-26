import json
import os
import tempfile
import unittest

from ceunia.learning_continuum import (
    EvidenceRecord, LearningContinuum, MetricDirection,
)
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_engine import NeogenesisEngine, NeogenesisObservation, PatternStatus
from ceunia.neogenesis_runtime import EvidenceLevel, NeogenesisRuntime
from ceunia.omega12_verifiable_memory import VerifiableMemory


def observation(i, context, *, provenance="observed", entities=("agent-a", "agent-b")):
    return NeogenesisObservation(
        event_id=f"persistent-obs-{i}",
        occurred_at=f"2026-12-26T20:00:{i:02d}+00:00",
        entity_ids=entities,
        relation_type="co_creation",
        context_id=context,
        outcome="shared_artifact",
        evidence_ref=f"artifact-sha:{i}",
        consented_entity_ids=entities,
        provenance=provenance,
    )


class NeogenesisPersistenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "ceunia.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)

    def tearDown(self):
        try:
            self.ledger.close()
        finally:
            self.tmp.cleanup()

    def make_candidate(self, engine):
        for i, context in enumerate(("context-a", "context-b", "context-c"), 1):
            engine.ingest(observation(i, context))
        return engine.assess(occurred_at="2026-12-26T20:01:00+00:00")

    def test_runtime_events_and_candidate_survive_restart(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        result = self.make_candidate(engine)
        self.assertEqual(result[0].status, PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW)
        self.assertTrue(self.ledger.verify()["valid"])
        head = engine.runtime.head_hash
        event_count = len(engine.runtime.events)
        self.ledger.close()

        ledger2 = VerifiableMemory(self.path)
        memory2 = LivingMemoryEngine(ledger2)
        restored = NeogenesisEngine(memory_engine=memory2)
        self.assertEqual(len(restored.runtime.events), event_count)
        self.assertEqual(restored.runtime.head_hash, head)
        self.assertEqual(len(restored._observations), 3)
        before = len(restored.runtime.events)
        repeated = restored.assess(occurred_at="2026-12-26T20:02:00+00:00")
        self.assertEqual(repeated[0].status, PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW)
        self.assertEqual(len(restored.runtime.events), before)
        candidates = memory2.retrieve(
            "CEUNIA_NEOGENESIS_CANDIDATE_V1",
            tags=("neogenesis_omega3", "candidate"),
            memory_types=("learning_candidate",),
            statuses=("candidate",),
        )
        self.assertEqual(len(candidates), 1)
        self.assertTrue(restored.verify_persistence()["valid"])
        ledger2.close()
        self.ledger = VerifiableMemory(self.path)

    def test_learning_continuum_shares_persistent_runtime_sink(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        continuum = LearningContinuum(runtime=engine.runtime)
        baseline = EvidenceRecord(
            record_id="base-1", module="m", domain="d", task_family="f",
            protocol="p", comparison_group="g", metric="mae", value=0.5,
            unit="ratio", direction=MetricDirection.LOWER, sample_size=100,
            evidence_level=EvidenceLevel.VERIFIED, scope="synthetic",
            observed_at="2026-12-26T20:00:00+00:00",
        )
        candidate = EvidenceRecord(
            record_id="candidate-1", module="m", domain="d", task_family="f",
            protocol="p", comparison_group="g", metric="mae", value=0.4,
            unit="ratio", direction=MetricDirection.LOWER, sample_size=100,
            evidence_level=EvidenceLevel.VERIFIED, scope="synthetic",
            observed_at="2026-12-26T20:00:00+00:00",
        )
        continuum.evaluate(
            baseline=baseline, candidate=candidate, event_prefix="shared-learning",
            occurred_at="2026-12-26T20:00:01+00:00",
            pa_decision="wait", rationale="review synthetic-only result",
        )
        stored = self.ledger.db.execute(
            "SELECT COUNT(*) FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT'"
        ).fetchone()[0]
        self.assertEqual(stored, 2)
        self.assertTrue(self.ledger.verify()["valid"])

    def test_runtime_sink_failure_blocks_in_memory_append(self):
        def fail_sink(event, sequence):
            raise OSError("ledger unavailable")
        runtime = NeogenesisRuntime(event_sink=fail_sink)
        with self.assertRaisesRegex(OSError, "ledger unavailable"):
            runtime.observe(
                event_id="sink-failure", occurred_at="2026-12-26T20:00:00+00:00",
                content="must not append without durable write",
                evidence_level=EvidenceLevel.PROVISIONAL,
            )
        self.assertEqual(runtime.events, ())

    def test_persisting_same_runtime_event_is_idempotent(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        engine.ingest(observation(1, "context-a"))
        event = engine.runtime.events[0]
        engine.persistence.persist_event(event, 0)
        count = self.ledger.db.execute(
            "SELECT COUNT(*) FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT'"
        ).fetchone()[0]
        self.assertEqual(count, 1)

    def test_candidate_review_uses_living_memory_status(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        self.make_candidate(engine)
        candidates = self.memory.retrieve(
            "CEUNIA_NEOGENESIS_CANDIDATE_V1",
            tags=("neogenesis_omega3", "candidate"),
            memory_types=("learning_candidate",),
            statuses=("candidate",),
        )
        memory_id = candidates[0]["memory_id"]
        reviewed = engine.review_candidate(
            memory_id, reviewer="reviewer-1", decision="approve",
            rationale="Evidence reviewed; candidate retained as approved knowledge.",
            evidence_refs=("review-artifact-1",),
        )
        self.assertEqual(reviewed["to_status"], "approved")
        self.assertEqual(self.memory.get(memory_id)["status"], "approved")
        self.assertTrue(engine.verify_persistence()["valid"])

    def test_entity_identifiers_are_not_persisted(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        engine.ingest(observation(1, "context-a"))
        rows = self.ledger.db.execute("SELECT payload_json FROM payloads").fetchall()
        serialized = "\n".join(row[0] for row in rows)
        self.assertNotIn("agent-a", serialized)
        self.assertNotIn("agent-b", serialized)

    def test_corrupted_runtime_record_blocks_restore(self):
        engine = NeogenesisEngine(memory_engine=self.memory)
        engine.ingest(observation(1, "context-a"))
        row = self.ledger.db.execute(
            "SELECT event_id FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT' LIMIT 1"
        ).fetchone()
        payload = self.ledger.read(row[0])["payload"]
        payload["event"]["content"] += "tampered"
        with self.ledger.db:
            self.ledger.db.execute(
                "UPDATE payloads SET payload_json=? WHERE event_id=?",
                (json.dumps(payload, sort_keys=True, separators=(",", ":")), row[0]),
            )
        self.ledger.close()
        ledger2 = VerifiableMemory(self.path)
        memory2 = LivingMemoryEngine(ledger2)
        with self.assertRaisesRegex(RuntimeError, "living_memory_ledger_integrity_failed"):
            NeogenesisEngine(memory_engine=memory2)
        ledger2.close()
        self.ledger = VerifiableMemory(self.path)


if __name__ == "__main__":
    unittest.main()

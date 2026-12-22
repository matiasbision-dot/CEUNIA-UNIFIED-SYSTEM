import os
import tempfile
import unittest

from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.living_memory_engine import LivingMemoryEngine

class LivingMemoryEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "memory.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def test_persist_and_retrieve_after_reopen(self):
        item = self.memory.store(content="CEUNIA routing lesson", source="test",
                                 tags=["routing", "runtime"], confidence=.9)
        self.ledger.close()
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)
        found = self.memory.retrieve("routing lesson")
        self.assertEqual(found[0]["memory_id"], item["memory_id"])
        self.assertTrue(self.memory.verify()["valid"])

    def test_learning_candidate_requires_explicit_consolidation(self):
        item = self.memory.store(content="Candidate: lower latency improved throughput",
                                 memory_type="learning_candidate", source="experiment",
                                 confidence=.7)
        self.assertEqual(item["status"], "candidate")
        self.assertEqual(self.memory.retrieve("latency"), [])
        self.memory.consolidate(item["memory_id"], reviewer="human",
                                rationale="Reviewed against repeatable evidence",
                                evidence_refs=["experiment-01"])
        self.assertEqual(self.memory.retrieve("latency")[0]["status"], "approved")

    def test_quarantined_memory_is_not_returned_by_default(self):
        item = self.memory.store(content="untrusted imported claim", source="federated",
                                 status="quarantined")
        self.assertEqual(self.memory.retrieve("untrusted"), [])
        self.assertEqual(self.memory.retrieve("untrusted", statuses=["quarantined"])[0]["memory_id"],
                         item["memory_id"])

    def test_relations_and_filters(self):
        a = self.memory.store(content="Punto Albedrio reviews options", source="manual",
                              tags=["governance"])
        b = self.memory.store(content="Human approval gates execution", source="manual",
                              tags=["governance"])
        relation = self.memory.relate(a["memory_id"], b["memory_id"], "complements")
        self.assertEqual(relation["related_memory_id"], b["memory_id"])
        self.assertEqual(len(self.memory.retrieve("approval", tags=["governance"])), 1)

    def test_correction_preserves_previous_record(self):
        old = self.memory.store(content="old routing policy", source="manual")
        new = self.memory.store(content="corrected routing policy", source="review",
                                supersedes=old["memory_id"])
        self.assertEqual(self.memory.get(old["memory_id"])["content"], "old routing policy")
        self.assertEqual(self.memory.get(new["memory_id"])["supersedes"], old["memory_id"])

    def test_redaction_removes_content_and_chain_remains_verifiable(self):
        item = self.memory.store(content="private payload to redact", source="test")
        result = self.memory.forget(item["memory_id"], reason="user request")
        self.assertTrue(result["payload_removed"])
        self.assertTrue(self.memory.verify()["valid"])
        self.assertEqual(self.memory.retrieve("private payload"), [])

    def test_invalid_confidence_and_automatic_approval_rejected(self):
        with self.assertRaises(ValueError):
            self.memory.store(content="x", confidence=1.5)
        with self.assertRaises(ValueError):
            self.memory.store(content="x", status="approved")

if __name__ == "__main__":
    unittest.main()

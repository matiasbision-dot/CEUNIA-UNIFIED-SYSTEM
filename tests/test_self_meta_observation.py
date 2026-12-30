import json
import os
import tempfile
import unittest
from datetime import datetime, timezone

from ceunia.integration.self_meta_observation import run_self_observation_cycle
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.self_observation import ClaimType, ProgressClaim


FIXED = datetime(2026, 12, 30, 3, 0, tzinfo=timezone.utc)


def claim(claim_id, kind=ClaimType.INTENTION, **kwargs):
    return ProgressClaim(
        claim_id=claim_id, cycle_id="cycle-omega3", claim_type=kind,
        statement="CEUNIA self-observation implementation",
        actor="system", timestamp="2026-12-30T03:00:00Z",
        system_version="fc7ed0a", **kwargs,
    )


class SelfMetaObservationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "self-observation.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def test_cycle_records_three_orders_and_persists_them(self):
        result = run_self_observation_cycle(
            (claim("intent-1"),), memory=self.memory, clock=lambda: FIXED
        )
        self.assertTrue(result["chain_valid"])
        self.assertTrue(result["memory_valid"])
        self.assertEqual([x.order for x in result["observation_chain"]],
                         ["first_order", "second_order", "third_order"])
        self.assertEqual(result["candidate"], None)
        records = self.memory.retrieve(
            "bounded CEUNIA self-observation",
            tags=("self_observation",), memory_types=("episode",),
            statuses=("observed",), limit=10,
        )
        self.assertEqual(len(records), 3)
        self.assertFalse(result["promotion_authorized"])
        self.assertEqual(result["execution_status"], "not_executed")

    def test_gaps_create_unapproved_learning_candidate(self):
        result = run_self_observation_cycle(
            (claim("action-1", ClaimType.ACTION),), memory=self.memory,
            clock=lambda: FIXED,
        )
        self.assertIsNotNone(result["candidate"])
        self.assertEqual(result["candidate"]["status"], "candidate")
        candidate_payload = json.loads(result["candidate"]["content"])
        self.assertFalse(candidate_payload["promotion_authorized"])
        self.assertEqual(candidate_payload["execution_status"], "not_executed")

    def test_observations_survive_ledger_restart(self):
        result = run_self_observation_cycle(
            (claim("intent-1"),), memory=self.memory, clock=lambda: FIXED
        )
        expected_hashes = [x.content_hash for x in result["observation_chain"]]
        self.ledger.close()
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)
        rows = self.memory.retrieve(
            "bounded CEUNIA self-observation",
            tags=("self_observation",), memory_types=("episode",),
            statuses=("observed",), limit=10,
        )
        restored_hashes = []
        for row in rows:
            payload = json.loads(row["content"])
            restored_hashes.append(payload["content_hash"])
        self.assertEqual(set(restored_hashes), set(expected_hashes))
        self.assertTrue(self.memory.verify()["valid"])


if __name__ == "__main__":
    unittest.main()

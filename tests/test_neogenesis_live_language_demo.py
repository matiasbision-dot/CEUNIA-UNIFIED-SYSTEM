import os
import tempfile
import unittest

from examples.neogenesis_live_language_demo import run_demo
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory


class NeogenesisLiveLanguageDemoTests(unittest.TestCase):
    def test_lexical_and_music_inputs_share_one_runtime_and_metaobserver(self):
        result = run_demo()
        self.assertEqual(result["runtime_mode"], "volatile_demo_only")
        self.assertIsNone(result["persistence_verification"])
        self.assertEqual(result["event_count"], 2)
        self.assertEqual(len(result["events"]), 2)
        self.assertTrue(result["lexical_recorded"])
        self.assertEqual(result["meta_observation"]["order"], 3)
        self.assertEqual(result["meta_observation"]["observation_count"], 2)
        self.assertEqual(result["meta_observation"]["unknown_count"], 2)
        self.assertEqual(result["meta_observation"]["negative_count"], 0)
        self.assertEqual(result["adoption_status"], "not_adopted")
        self.assertEqual(result["authorization_status"], "not_granted")
        self.assertEqual(result["execution_status"], "not_executed")
        self.assertEqual({item["kind"] for item in result["events"]}, {"hypothesis"})

    def test_shared_ledger_persists_and_replays_both_language_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "ceunia.sqlite3")
            ledger = VerifiableMemory(path)
            memory = LivingMemoryEngine(ledger)

            first = run_demo(memory_engine=memory)
            self.assertEqual(first["runtime_mode"], "shared_living_memory_ledger")
            self.assertTrue(first["persistence_verification"]["valid"])
            self.assertEqual(first["event_count"], 2)
            stored = ledger.db.execute(
                "SELECT COUNT(*) FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT'"
            ).fetchone()[0]
            self.assertEqual(stored, 2)
            head = first["events"][-1]["digest"]
            ledger.close()

            ledger2 = VerifiableMemory(path)
            memory2 = LivingMemoryEngine(ledger2)
            replayed = run_demo(memory_engine=memory2)
            self.assertEqual(replayed["event_count"], 2)
            self.assertEqual(replayed["events"][-1]["digest"], head)
            self.assertTrue(replayed["persistence_verification"]["valid"])
            stored_after_replay = ledger2.db.execute(
                "SELECT COUNT(*) FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT'"
            ).fetchone()[0]
            self.assertEqual(stored_after_replay, 2)
            self.assertEqual(replayed["adoption_status"], "not_adopted")
            self.assertEqual(replayed["authorization_status"], "not_granted")
            self.assertEqual(replayed["execution_status"], "not_executed")
            ledger2.close()


if __name__ == "__main__":
    unittest.main()

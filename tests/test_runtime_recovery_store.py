import os
import tempfile
import unittest

from ceunia.runtime_recovery_store import (
    RuntimeRecoveryError,
    SQLiteRuntimeRecoveryStore,
)


class RuntimeRecoveryStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "runtime", "recovery.sqlite3")
        self.store = SQLiteRuntimeRecoveryStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def create(self, task_id="task-1"):
        return self.store.create_authorized(
            task_id=task_id,
            task_context_sha256="a" * 64,
            approval_id=f"approval-{task_id}",
            provider_id="provider-1",
            metadata={"principal": "operator"},
        )

    def test_state_transitions_are_durable_after_reopen(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT")
        self.store.transition("task-1", expected_state="RESERVATION_INTENT",
                              new_state="RESERVED",
                              metadata={"reservation_id": "r-1"})
        self.store.transition("task-1", expected_state="RESERVED",
                              new_state="DISPATCH_INTENT")
        reopened = SQLiteRuntimeRecoveryStore(self.path)
        current = reopened.get("task-1")
        self.assertEqual(current["state"], "DISPATCH_INTENT")
        self.assertEqual(current["metadata"]["reservation_id"], "r-1")
        self.assertEqual(len(reopened.unresolved()), 1)

    def test_interrupted_before_reservation_is_safe_terminal(self):
        self.create()
        recovered = self.store.mark_interrupted_as_unknown("task-1")
        self.assertEqual(recovered["state"], "FAILED_PRE_DISPATCH")
        self.assertEqual(self.store.unresolved(), [])

    def test_interrupted_after_reservation_requires_reconciliation(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT")
        self.store.transition("task-1", expected_state="RESERVATION_INTENT",
                              new_state="RESERVED",
                              metadata={"reservation_id": "r-1"})
        recovered = self.store.mark_interrupted_as_unknown("task-1")
        self.assertEqual(recovered["state"], "OUTCOME_UNKNOWN")
        self.assertFalse(recovered["metadata"]["automatic_retry"])
        self.assertEqual(self.store.unresolved(), [])

    def test_interrupted_during_reservation_requires_reconciliation(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT",
                              metadata={"reservation_idempotency_key": "stable-key"})
        recovered = self.store.mark_interrupted_as_unknown("task-1")
        self.assertEqual(recovered["state"], "OUTCOME_UNKNOWN")
        self.assertFalse(recovered["metadata"]["automatic_retry"])
        self.assertEqual(recovered["metadata"]["recovery"],
                         "interrupted_requires_reconciliation")

    def test_dispatch_intent_never_auto_retries(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT")
        self.store.transition("task-1", expected_state="RESERVATION_INTENT",
                              new_state="RESERVED")
        self.store.transition("task-1", expected_state="RESERVED",
                              new_state="DISPATCH_INTENT")
        recovered = self.store.mark_interrupted_as_unknown("task-1")
        self.assertEqual(recovered["state"], "OUTCOME_UNKNOWN")
        self.assertFalse(recovered["metadata"]["automatic_retry"])
        self.assertEqual(recovered["metadata"]["recovery"],
                         "interrupted_requires_reconciliation")

    def test_duplicate_task_and_invalid_transition_fail_closed(self):
        self.create()
        with self.assertRaisesRegex(RuntimeRecoveryError, "already_registered"):
            self.create()
        with self.assertRaisesRegex(ValueError, "transition_not_allowed"):
            self.store.transition("task-1", expected_state="AUTHORIZED",
                                  new_state="COMPLETED")

    def test_compare_and_transition_rejects_stale_state(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT")
        with self.assertRaisesRegex(RuntimeRecoveryError, "changed_concurrently"):
            self.store.transition("task-1", expected_state="AUTHORIZED",
                                  new_state="FAILED_PRE_DISPATCH")

    def test_terminal_state_is_idempotent_for_recovery(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="FAILED_PRE_DISPATCH")
        recovered = self.store.mark_interrupted_as_unknown("task-1")
        self.assertEqual(recovered["state"], "FAILED_PRE_DISPATCH")

    def test_memory_database_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "filesystem_path_required"):
            SQLiteRuntimeRecoveryStore(":memory:")


    def test_uncertain_reservation_is_visible_in_reconciliation_queue(self):
        self.create()
        self.store.transition("task-1", expected_state="AUTHORIZED",
                              new_state="RESERVATION_INTENT",
                              metadata={"reservation_idempotency_key":"stable-key"})
        self.store.transition("task-1", expected_state="RESERVATION_INTENT",
                              new_state="OUTCOME_UNKNOWN",
                              metadata={"uncertain_external_operation":"provider_reservation",
                                        "automatic_retry":False})
        queue = self.store.reconciliation_required()
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0]["task_id"], "task-1")
        self.assertEqual(queue[0]["metadata"]["reservation_idempotency_key"], "stable-key")
        self.assertEqual(self.store.unresolved(), [])

if __name__ == "__main__":
    unittest.main()

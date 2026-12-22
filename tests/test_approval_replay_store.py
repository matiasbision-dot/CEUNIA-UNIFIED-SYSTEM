import multiprocessing
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from ceunia.approval_replay_store import ApprovalReplayError, SQLiteApprovalReplayStore


def _consume_in_process(path, barrier, outcomes, approval_id, task_id, expires_at):
    store = SQLiteApprovalReplayStore(path)
    barrier.wait(timeout=10)
    try:
        store.consume(
            approval_id=approval_id, task_id=task_id, principal="operator",
            provider_id="provider-a", scope="provider:invoke",
            expires_at=datetime.fromisoformat(expires_at),
        )
        outcomes.put("won")
    except ApprovalReplayError:
        outcomes.put("rejected")


class ApprovalReplayStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "approval-replay.sqlite3")
        self.store = SQLiteApprovalReplayStore(self.path)
        self.expiry = datetime.now(timezone.utc) + timedelta(minutes=5)

    def tearDown(self):
        self.tmp.cleanup()

    def claim(self, approval_id="approval-1", task_id="task-1", **overrides):
        values = dict(
            approval_id=approval_id, task_id=task_id, principal="operator",
            provider_id="provider-a", scope="provider:invoke", expires_at=self.expiry,
        )
        values.update(overrides)
        return self.store.consume(**values)

    def test_consumption_is_persisted_after_reopen(self):
        receipt = self.claim()
        reopened = SQLiteApprovalReplayStore(self.path)
        self.assertEqual(receipt["status"], "CONSUMED_ONCE")
        self.assertTrue(reopened.is_consumed("approval-1"))
        reconciled = reopened.get_receipt_for_task("task-1")
        self.assertEqual(reconciled["approval_id"], "approval-1")
        self.assertEqual(reconciled["task_id"], "task-1")
        with self.assertRaisesRegex(ApprovalReplayError, "already_consumed"):
            reopened.consume(
                approval_id="approval-1", task_id="task-1", principal="operator",
                provider_id="provider-a", scope="provider:invoke", expires_at=self.expiry,
            )

    def test_same_task_cannot_be_consumed_with_a_second_approval(self):
        self.claim()
        with self.assertRaisesRegex(ApprovalReplayError, "already_consumed"):
            self.claim(approval_id="approval-2")

    def test_same_approval_cannot_be_reused_for_another_task(self):
        self.claim()
        with self.assertRaisesRegex(ApprovalReplayError, "already_consumed"):
            self.claim(task_id="task-2")

    def test_expired_approval_is_rejected_without_consumption(self):
        expired = datetime.now(timezone.utc) - timedelta(seconds=1)
        with self.assertRaisesRegex(ApprovalReplayError, "expired"):
            self.claim(expires_at=expired)
        self.assertFalse(self.store.is_consumed("approval-1"))

    def test_naive_expiry_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            self.claim(expires_at=datetime.now())

    def test_concurrent_consumption_has_exactly_one_winner(self):
        barrier = threading.Barrier(8)

        def attempt(index):
            local = SQLiteApprovalReplayStore(self.path)
            barrier.wait()
            try:
                local.consume(
                    approval_id=f"approval-{index}", task_id="one-task",
                    principal="operator", provider_id="provider-a",
                    scope="provider:invoke", expires_at=self.expiry,
                )
                return "won"
            except ApprovalReplayError:
                return "rejected"

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(attempt, range(8)))
        self.assertEqual(outcomes.count("won"), 1)
        self.assertEqual(outcomes.count("rejected"), 7)


    def test_expiry_is_rechecked_at_transaction_boundary(self):
        # A deterministic injected clock is evaluated at the consume boundary.
        expired = datetime.now(timezone.utc) - timedelta(seconds=1)
        with self.assertRaisesRegex(ApprovalReplayError, "expired"):
            self.store.consume(
                approval_id="approval-expired", task_id="task-expired",
                principal="operator", provider_id="provider-a",
                scope="provider:invoke", expires_at=expired,
                now=datetime.now(timezone.utc),
            )
        self.assertFalse(self.store.is_consumed("approval-expired"))

    def test_cross_process_consumption_has_exactly_one_winner(self):
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(2)
        outcomes = ctx.Queue()
        expiry = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
        workers = [
            ctx.Process(
                target=_consume_in_process,
                args=(self.path, barrier, outcomes, f"process-approval-{i}", "one-process-task", expiry),
            )
            for i in range(2)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=20)
        self.assertTrue(all(worker.exitcode == 0 for worker in workers))
        results = [outcomes.get(timeout=2) for _ in workers]
        self.assertEqual(results.count("won"), 1)
        self.assertEqual(results.count("rejected"), 1)

    def test_parent_directory_is_created(self):
        nested_path = os.path.join(self.tmp.name, "nested", "ledger.sqlite3")
        store = SQLiteApprovalReplayStore(nested_path)
        self.assertTrue(os.path.exists(nested_path))
        self.assertFalse(store.is_consumed("not-yet-consumed"))

    def test_memory_database_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "filesystem_path"):
            SQLiteApprovalReplayStore(":memory:")


if __name__ == "__main__":
    unittest.main()

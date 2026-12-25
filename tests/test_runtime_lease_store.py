import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from ceunia.runtime_lease_store import RuntimeLeaseError, SQLiteRuntimeLeaseStore


class RuntimeLeaseStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "runtime", "leases.sqlite3")
        self.store = SQLiteRuntimeLeaseStore(self.path)
        self.now = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.tmp.cleanup()

    def test_acquire_and_reject_concurrent_owner(self):
        lease = self.store.acquire("task-1", "worker-a", lease_seconds=30, now=self.now)
        self.assertEqual(lease["fencing_token"], 1)
        with self.assertRaisesRegex(RuntimeLeaseError, "already_held"):
            self.store.acquire("task-1", "worker-b", lease_seconds=30, now=self.now)

    def test_expiry_reacquire_increments_fencing_token(self):
        first = self.store.acquire("task-1", "worker-a", lease_seconds=10, now=self.now)
        second = self.store.acquire("task-1", "worker-b", lease_seconds=10,
                                    now=self.now + timedelta(seconds=11))
        self.assertEqual(second["fencing_token"], first["fencing_token"] + 1)
        with self.assertRaisesRegex(RuntimeLeaseError, "not_current"):
            self.store.assert_current("task-1", "worker-a", first["fencing_token"],
                                      now=self.now + timedelta(seconds=11))
        self.store.assert_current("task-1", "worker-b", second["fencing_token"],
                                  now=self.now + timedelta(seconds=11))

    def test_stale_owner_cannot_renew_or_release_new_lease(self):
        first = self.store.acquire("task-1", "worker-a", lease_seconds=5, now=self.now)
        second = self.store.acquire("task-1", "worker-b", lease_seconds=20,
                                    now=self.now + timedelta(seconds=6))
        with self.assertRaisesRegex(RuntimeLeaseError, "not_current"):
            self.store.renew("task-1", "worker-a", first["fencing_token"],
                             lease_seconds=20, now=self.now + timedelta(seconds=6))
        self.assertFalse(self.store.release("task-1", "worker-a", first["fencing_token"]))
        self.assertTrue(self.store.release("task-1", "worker-b", second["fencing_token"]))

    def test_renew_preserves_token_and_extends_expiry(self):
        lease = self.store.acquire("task-1", "worker-a", lease_seconds=10, now=self.now)
        renewed = self.store.renew("task-1", "worker-a", lease["fencing_token"],
                                   lease_seconds=60, now=self.now + timedelta(seconds=5))
        self.assertEqual(renewed["fencing_token"], lease["fencing_token"])
        self.assertGreater(datetime.fromisoformat(renewed["expires_at"]),
                           datetime.fromisoformat(lease["expires_at"]))

    def test_released_token_is_not_reused_after_reopen(self):
        first = self.store.acquire("task-1", "worker-a", lease_seconds=10, now=self.now)
        self.assertTrue(self.store.release("task-1", "worker-a", first["fencing_token"]))
        reopened = SQLiteRuntimeLeaseStore(self.path)
        second = reopened.acquire("task-1", "worker-b", lease_seconds=10, now=self.now)
        self.assertEqual(second["fencing_token"], first["fencing_token"] + 1)

    def test_expired_lease_cannot_be_asserted(self):
        lease = self.store.acquire("task-1", "worker-a", lease_seconds=1, now=self.now)
        with self.assertRaisesRegex(RuntimeLeaseError, "not_current"):
            self.store.assert_current("task-1", "worker-a", lease["fencing_token"],
                                      now=self.now + timedelta(seconds=1))

    def test_timezone_and_ttl_validation(self):
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            self.store.acquire("task-1", "worker-a", lease_seconds=1,
                               now=datetime(2026, 12, 22))
        with self.assertRaisesRegex(ValueError, "finite_and_positive"):
            self.store.acquire("task-1", "worker-a", lease_seconds=0, now=self.now)

    def test_memory_database_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "filesystem_path_required"):
            SQLiteRuntimeLeaseStore(":memory:")


if __name__ == "__main__":
    unittest.main()

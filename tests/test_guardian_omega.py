import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from ceunia.guardian_omega import (
    GuardianError, append_ledger_event, build_artifact_record,
    sha256_file, verify_artifact_record, verify_ledger,
)


class GuardianOmegaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "original.txt").write_text("CEUNIA provenance test", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def make_record(self, **changes):
        args = dict(root=self.root, path="original.txt", artifact_id="a-001",
                    source="authorized-local-file", consent=True,
                    declared_created_at="2026-12-11T10:00:00-03:00")
        args.update(changes)
        return build_artifact_record(**args)

    def test_sha256_matches_standard(self):
        expected = hashlib.sha256(b"CEUNIA provenance test").hexdigest()
        self.assertEqual(sha256_file(self.root / "original.txt"), expected)

    def test_declared_and_observed_dates_are_separate(self):
        record = self.make_record()
        self.assertEqual(record["declared_created_at"], "2026-12-11T10:00:00-03:00")
        self.assertTrue(record["observed_registered_at"])
        self.assertEqual(record["authorship_conclusion"], "NOT_ASSESSED")

    def test_missing_consent_and_date_raise_flags(self):
        record = self.make_record(consent=False, declared_created_at=None)
        self.assertIn("CONSENT_NOT_RECORDED", record["provenance_flags"])
        self.assertIn("DECLARED_CREATION_TIME_MISSING", record["provenance_flags"])

    def test_path_outside_root_is_rejected(self):
        outside = self.root.parent / "guardian-outside-test.txt"
        outside.write_text("outside", encoding="utf-8")
        try:
            with self.assertRaises(GuardianError):
                self.make_record(path=outside)
        finally:
            outside.unlink(missing_ok=True)

    def test_invalid_classification_is_rejected(self):
        with self.assertRaises(GuardianError):
            self.make_record(classification="S4")

    def test_registered_file_integrity_and_post_registration_change(self):
        record = self.make_record()
        self.assertTrue(verify_artifact_record(root=self.root, record=record)["valid"])
        (self.root / "original.txt").write_text("changed after registration", encoding="utf-8")
        result = verify_artifact_record(root=self.root, record=record)
        self.assertFalse(result["valid"])
        self.assertEqual(result["error"], "ARTIFACT_SIZE_MISMATCH")

    def test_missing_registered_file_is_reported(self):
        record = self.make_record()
        (self.root / "original.txt").unlink()
        result = verify_artifact_record(root=self.root, record=record)
        self.assertFalse(result["valid"])
        self.assertEqual(result["error"], "ARTIFACT_UNAVAILABLE_OR_UNSAFE")

    def test_duplicate_artifact_id_is_rejected(self):
        ledger = self.root / "cer" / "guardian.jsonl"
        append_ledger_event(ledger, self.make_record())
        with self.assertRaises(GuardianError):
            append_ledger_event(ledger, self.make_record())

    def test_malformed_ledger_refuses_append(self):
        ledger = self.root / "cer" / "guardian.jsonl"
        ledger.parent.mkdir()
        ledger.write_text('{"broken": true}\n', encoding="utf-8")
        with self.assertRaises(GuardianError):
            append_ledger_event(ledger, self.make_record())

    def test_hash_chain_and_tamper_detection(self):
        ledger = self.root / "cer" / "guardian.jsonl"
        append_ledger_event(ledger, self.make_record())
        append_ledger_event(ledger, self.make_record(artifact_id="a-002"))
        self.assertEqual(verify_ledger(ledger), {"valid": True, "events": 2, "error": None})
        lines = ledger.read_text(encoding="utf-8").splitlines()
        event = json.loads(lines[0])
        event["record"]["source"] = "tampered"
        lines[0] = json.dumps(event, sort_keys=True)
        ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(verify_ledger(ledger)["valid"])


    def test_same_size_content_change_is_detected_by_hash(self):
        record = self.make_record()
        (self.root / "original.txt").write_text("CEUNIA provenance test!", encoding="utf-8")
        result = verify_artifact_record(root=self.root, record=record)
        self.assertFalse(result["valid"])
        self.assertEqual(result["error"], "ARTIFACT_HASH_MISMATCH")


if __name__ == "__main__":
    unittest.main()

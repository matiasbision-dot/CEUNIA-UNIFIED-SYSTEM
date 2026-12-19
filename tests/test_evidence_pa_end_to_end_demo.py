import hashlib
import json
import unittest
import tempfile
from pathlib import Path

from examples.ceunia_evidence_pa_demo import run_demo, verify_exported_jsonl, write_artifacts


class EvidencePaEndToEndDemoTests(unittest.TestCase):
    def test_favorable_neutral_and_negative_paths_are_distinguished(self):
        report = run_demo()
        self.assertEqual(report["cases"]["favorable"]["status"], "synthetic_only")
        self.assertEqual(report["cases"]["neutral"]["status"], "no_demonstrated_gain")
        self.assertEqual(report["cases"]["negative"]["status"], "negative_result")
        self.assertTrue(report["negative_evidence_preserved"])
        self.assertTrue(all(
            not case["promotion_authorized"] for case in report["cases"].values()
        ))

    def test_pa_is_consultative_and_never_executes_or_promotes(self):
        report = run_demo()
        self.assertEqual(report["pa_decisions"], ["wait", "wait", "wait"])
        self.assertTrue(report["no_action_executed"])
        self.assertFalse(report["promotion_authorized"])
        self.assertEqual(report["event_count"], 6)
        self.assertEqual(report["event_kinds"].count("punto_albedrio"), 3)
        self.assertEqual(report["event_kinds"].count("evaluation"), 3)

    def test_exported_chain_is_independently_verified_and_tampering_fails(self):
        report = run_demo()
        jsonl = report["event_log_jsonl"]
        self.assertTrue(report["hash_chain_valid"])
        self.assertTrue(report["exported_jsonl_valid"])
        self.assertTrue(verify_exported_jsonl(jsonl))
        lines = jsonl.splitlines()
        first_event = json.loads(lines[0])
        first_event["content"] += " tampered"
        lines[0] = json.dumps(
            first_event, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        )
        tampered = "\n".join(lines)
        self.assertNotEqual(jsonl, tampered)
        self.assertFalse(verify_exported_jsonl(tampered))

    def test_persisted_report_and_ledger_bytes_match_manifest(self):
        report = run_demo()
        with tempfile.TemporaryDirectory() as tmp:
            manifest = write_artifacts(report, Path(tmp))
            report_bytes = (Path(tmp) / "report.json").read_bytes()
            ledger_bytes = (Path(tmp) / "events.jsonl").read_bytes()
            self.assertEqual(hashlib.sha256(report_bytes).hexdigest(), manifest["report_file_sha256"])
            self.assertEqual(hashlib.sha256(ledger_bytes).hexdigest(), manifest["jsonl_sha256"])

    def test_hashes_and_report_digest_are_reproducible(self):
        first = run_demo()
        second = run_demo()
        self.assertEqual(first["jsonl_sha256"], second["jsonl_sha256"])
        self.assertEqual(first["fixture_sha256"], second["fixture_sha256"])
        expected = first["report_sha256"]
        payload = dict(first)
        payload.pop("report_sha256")
        actual = hashlib.sha256(json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(expected, actual)


if __name__ == "__main__":
    unittest.main()

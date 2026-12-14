import hashlib
import json
import unittest

from examples.ceunia_evidence_pa_demo import run_demo


class EvidencePaEndToEndDemoTests(unittest.TestCase):
    def test_favorable_neutral_and_negative_paths_are_distinguished(self):
        report = run_demo()
        self.assertEqual(report["cases"]["favorable"]["status"], "synthetic_only")
        self.assertEqual(report["cases"]["neutral"]["status"], "no_demonstrated_gain")
        self.assertEqual(report["cases"]["negative"]["status"], "negative_result")
        self.assertTrue(report["negative_evidence_preserved"])

    def test_pa_is_consultative_and_never_executes_or_promotes(self):
        report = run_demo()
        self.assertEqual(report["pa_decisions"], ["wait", "wait", "wait"])
        self.assertFalse(report["no_action_executed"] is False)
        self.assertFalse(report["promotion_authorized"])
        self.assertEqual(report["event_count"], 6)
        self.assertEqual(report["event_kinds"].count("punto_albedrio"), 3)
        self.assertEqual(report["event_kinds"].count("evaluation"), 3)

    def test_hash_chain_and_report_digest_are_reproducible(self):
        first = run_demo()
        second = run_demo()
        self.assertTrue(first["hash_chain_valid"])
        self.assertEqual(first["jsonl_sha256"], second["jsonl_sha256"])
        expected = first["report_sha256"]
        payload = dict(first)
        payload.pop("report_sha256")
        actual = hashlib.sha256(json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(expected, actual)
        self.assertEqual(first["fixture_sha256"], second["fixture_sha256"])


if __name__ == "__main__":
    unittest.main()

import unittest
from ceunia.omega18_singular_emergence import EvidenceEvent, SingularEmergenceLedger

def event(i, cap="speech", outcome="supported", consent=True, time="2026-12-01T10:00:00+00:00"):
    return EvidenceEvent(str(i), time, cap, outcome, "ctx-1", "evidence:"+str(i), consent)

class Omega18Tests(unittest.TestCase):
    def test_append_and_export(self):
        ledger = SingularEmergenceLedger()
        ledger.append(event(1))
        self.assertIn('"event_id":"1"', ledger.export_json())

    def test_duplicate_rejected(self):
        ledger = SingularEmergenceLedger()
        ledger.append(event(1))
        with self.assertRaises(ValueError):
            ledger.append(event(1))

    def test_consent_required(self):
        with self.assertRaises(ValueError):
            event(1, consent=False).validate()

    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            event(1, time="2026-12-01T10:00:00").validate()

    def test_simulated_evidence_rejected(self):
        e = EvidenceEvent("1", "2026-12-01T10:00:00+00:00", "speech",
                          "supported", "ctx", "ref", True, "simulated")
        with self.assertRaises(ValueError):
            e.validate()

    def test_insufficient_evidence_holds(self):
        ledger = SingularEmergenceLedger()
        ledger.append(event(1))
        result = ledger.evaluate()
        self.assertEqual(result.readiness, "HOLD_INSUFFICIENT_OR_MIXED_FUNCTIONAL_EVIDENCE")
        self.assertFalse(result.execution_authorized)

    def test_required_capabilities_and_governance(self):
        ledger = SingularEmergenceLedger()
        for cap in ("speech", "listening", "dialogue", "self_review"):
            for i in range(3):
                ledger.append(event(f"{cap}-{i}", cap=cap))
        result = ledger.evaluate(governance_checks={"review": True, "consent": True})
        self.assertEqual(result.autonomy_level, 3)
        self.assertFalse(result.execution_authorized)

    def test_governance_incomplete_does_not_advance(self):
        ledger = SingularEmergenceLedger()
        for cap in ("speech", "listening", "dialogue", "self_review"):
            for i in range(3):
                ledger.append(event(f"{cap}-{i}", cap=cap))
        result = ledger.evaluate(governance_checks={"review": True, "privacy": False})
        self.assertEqual(result.autonomy_level, 2)

    def test_strict_event_and_governance_types(self):
        with self.assertRaises(ValueError):
            EvidenceEvent(7, "2026-12-01T10:00:00+00:00", "speech", "supported", "ctx", "ref", True).validate()
        with self.assertRaises(ValueError):
            event(2, consent="yes").validate()
        with self.assertRaises(ValueError):
            SingularEmergenceLedger().evaluate(minimum_observations=True)
        with self.assertRaisesRegex(ValueError, "iterable_of_names"):
            SingularEmergenceLedger().evaluate(required_capabilities="speech")
        with self.assertRaisesRegex(ValueError, "governance_check_values"):
            SingularEmergenceLedger().evaluate(governance_checks={"review": 1})

    def test_readiness_does_not_change_autonomy(self):
        result = SingularEmergenceLedger().evaluate()
        self.assertFalse(result.execution_authorized)
        self.assertFalse(result.autonomy_changed)

    def test_digest_stable(self):
        ledger = SingularEmergenceLedger()
        ledger.append(event(1))
        self.assertEqual(ledger.digest(), ledger.digest())

if __name__ == "__main__":
    unittest.main()

import unittest

from ceunia_midi_omega import (
    Affinity, Capabilities, CouplingSession, EventLedger, Participant, State, demo
)


def participant(name, authenticated=True, latency=4.0, jitter=1.0, protocols=("MIDI1",)):
    return Participant(
        name,
        Capabilities(protocols=protocols, latency_ms=latency, jitter_ms=jitter),
        authenticated=authenticated,
    )


class CouplingSessionTests(unittest.TestCase):
    def session(self, host=None, guest=None):
        return CouplingSession(host or participant("host"), guest or participant("guest"))

    def to_probe(self, session):
        session.identify()
        session.authenticate()
        session.exchange_capabilities()
        session.probe()

    def to_review(self, session):
        self.to_probe(session)
        session.review(True, True)

    def test_happy_path_reaches_active(self):
        s = self.session()
        self.to_review(s)
        s.authorize({"NOTE_ON", "NOTE_OFF"})
        s.synchronize()
        s.activate()
        self.assertEqual(s.state, State.ACTIVE)
        self.assertTrue(s.ledger.verify())

    def test_unauthenticated_guest_is_quarantined(self):
        s = self.session(guest=participant("guest", authenticated=False))
        s.identify()
        s.authenticate()
        self.assertEqual(s.state, State.QUARANTINED)
        self.assertEqual(s.pa_recommendation.value, "ISOLATE")

    def test_no_common_protocol_is_quarantined(self):
        s = self.session(guest=participant("guest", protocols=("OSC",)))
        s.identify()
        s.authenticate()
        s.exchange_capabilities()
        self.assertEqual(s.state, State.QUARANTINED)

    def test_unsafe_probe_is_blocked(self):
        s = self.session()
        s.identify()
        s.authenticate()
        s.exchange_capabilities()
        s.probe(safe_probe=False)
        self.assertEqual(s.state, State.QUARANTINED)

    def test_one_sided_consent_rejects(self):
        s = self.session()
        self.to_probe(s)
        s.review(True, False)
        self.assertEqual(s.state, State.REJECTED)
        self.assertFalse(s.permissions)

    def test_both_parties_must_consent(self):
        s = self.session()
        self.to_probe(s)
        s.review(False, True)
        self.assertEqual(s.state, State.REJECTED)

    def test_sensitive_permission_requires_human_approval(self):
        s = self.session()
        self.to_review(s)
        s.authorize({"TRANSPORT_START"})
        self.assertEqual(s.state, State.QUARANTINED)
        self.assertEqual(s.pa_recommendation.value, "HUMAN_REVIEW")

    def test_minimum_scope_is_preserved(self):
        s = self.session()
        self.to_review(s)
        s.authorize({"NOTE_ON"})
        self.assertEqual(s.permissions, frozenset({"NOTE_ON"}))

    def test_missing_sync_metrics_quarantines(self):
        host = participant("host", latency=None)
        guest = participant("guest")
        s = self.session(host, guest)
        self.to_review(s)
        s.authorize({"NOTE_ON"})
        s.synchronize()
        self.assertEqual(s.state, State.QUARANTINED)

    def test_sync_budget_exceeded_quarantines(self):
        s = self.session(guest=participant("guest", latency=80, jitter=12))
        self.to_review(s)
        s.authorize({"NOTE_ON"})
        s.synchronize()
        self.assertEqual(s.state, State.QUARANTINED)
        self.assertEqual(s.pa_recommendation.value, "ADAPT")

    def test_revoke_clears_permissions(self):
        s = self.session()
        self.to_review(s)
        s.authorize({"NOTE_ON"})
        s.synchronize()
        s.activate()
        s.revoke("participant withdrew")
        self.assertEqual(s.state, State.REVOKED)
        self.assertFalse(s.permissions)

    def test_invalid_transition_raises(self):
        s = self.session()
        with self.assertRaises(RuntimeError):
            s.activate()

    def test_duplicate_participant_ids_rejected(self):
        with self.assertRaises(ValueError):
            CouplingSession(participant("same"), participant("same"))

    def test_affinity_range_validation(self):
        with self.assertRaises(ValueError):
            Affinity(rhythmic_fit=1.2)

    def test_ledger_detects_tampering(self):
        s = self.session()
        self.assertTrue(s.ledger.verify())
        event = s.ledger.events[0]
        s.ledger.events[0] = event.__class__(
            **{**event.__dict__, "action": "TAMPERED"}
        )
        self.assertFalse(s.ledger.verify())

    def test_demo_is_offline_and_reproducible_in_shape(self):
        result = demo()
        self.assertEqual(result["state"], "ACTIVE")
        self.assertTrue(result["cer_chain_valid"])
        self.assertFalse(result["hardware_io"])
        self.assertEqual(result["events"], 9)


if __name__ == "__main__":
    unittest.main()

import unittest
from ceunia.omega19_universal_singular_admin import (
    Observation, Singular, UniversalSingularAdministrator
)

def setup_admin(minimum=2):
    admin = UniversalSingularAdministrator(minimum_observations=minimum)
    admin.register(Singular("A", "artificial", ("research",)))
    admin.register(Singular("B", "human", ("research",)))
    return admin

def obs(i, sid="A", peers=(), cap="communication", outcome="supported",
        mode="individual", utility=None, assistance=False, task="T1", ctx="C1"):
    return Observation(
        str(i), "2026-12-14T08:00:00+00:00", sid, tuple(peers), cap,
        outcome, ctx, task, "evidence:"+str(i), "reviewer-1", "research",
        mode, utility, assistance
    )

class Omega19Tests(unittest.TestCase):
    def test_register_and_consent_scope(self):
        admin = setup_admin()
        with self.assertRaises(ValueError):
            admin.record(Observation(
                "x", "2026-12-14T08:00:00+00:00", "A", (), "communication",
                "supported", "C", "T", "ref", "r", "outside"
            ))

    def test_duplicate_singular_rejected(self):
        admin = setup_admin()
        with self.assertRaises(ValueError):
            admin.register(Singular("A", "artificial", ("research",)))

    def test_duplicate_event_rejected(self):
        admin = setup_admin()
        admin.record(obs(1))
        with self.assertRaises(ValueError):
            admin.record(obs(1))

    def test_inter_singular_requires_peer(self):
        admin = setup_admin()
        with self.assertRaises(ValueError):
            admin.record(obs(1, mode="inter_singular"))

    def test_punto_albedrio_waits_for_evidence(self):
        admin = setup_admin()
        self.assertEqual(admin.punto_albedrio("A").recommendation, "WAIT")
        self.assertFalse(admin.punto_albedrio("A").execution_authorized)

    def test_functional_signal_requires_minimum_observations(self):
        admin = setup_admin()
        admin.record(obs(1))
        result = [x for x in admin.assess_capabilities()
                  if x.singular_id == "A" and x.capability == "communication"][0]
        self.assertEqual(result.status, "INSUFFICIENT_EVIDENCE")
        admin.record(obs(2, task="T2", ctx="C2"))
        result = [x for x in admin.assess_capabilities()
                  if x.singular_id == "A" and x.capability == "communication"][0]
        self.assertEqual(result.status, "FUNCTIONAL_SIGNAL_SUPPORTED")

    def test_resonance_requires_matched_individual_baseline(self):
        admin = setup_admin()
        admin.record(obs(1, sid="A", peers=("B",), mode="inter_singular",
                         utility=.9, task="T1", ctx="C1"))
        result = admin.assess_resonance()[0]
        self.assertEqual(result.status, "INSUFFICIENT_MATCHED_BASELINE")
        admin.record(obs(2, sid="A", utility=.6, task="T1", ctx="C1"))
        admin.record(obs(3, sid="B", utility=.7, task="T1", ctx="C1"))
        result = admin.assess_resonance()[0]
        self.assertAlmostEqual(result.resonance_delta, .25)

    def test_resonance_requires_each_participant_baseline(self):
        admin = setup_admin()
        admin.record(obs(1, sid="A", peers=("B",), mode="inter_singular",
                         utility=.9, task="T1", ctx="C1"))
        admin.record(obs(2, sid="A", utility=.6, task="T1", ctx="C1"))
        result = admin.assess_resonance()[0]
        self.assertEqual(result.status, "INSUFFICIENT_MATCHED_BASELINE")

    def test_resonance_averages_repeated_trials(self):
        admin = setup_admin()
        admin.record(obs(1, sid="A", peers=("B",), mode="inter_singular",
                         utility=.8, task="T1", ctx="C1"))
        admin.record(obs(2, sid="A", peers=("B",), mode="inter_singular",
                         utility=1.0, task="T1", ctx="C1"))
        admin.record(obs(3, sid="A", utility=.5, task="T1", ctx="C1"))
        admin.record(obs(4, sid="B", utility=.7, task="T1", ctx="C1"))
        result = admin.assess_resonance()[0]
        self.assertAlmostEqual(result.mean_interaction_utility, .9)
        self.assertAlmostEqual(result.mean_individual_baseline, .6)
        self.assertEqual(result.matched_contexts, 1)

    def test_punto_albedrio_uses_declared_scope(self):
        admin = setup_admin()
        admin.record(obs(1))
        admin.record(obs(2, task="T2", ctx="C2"))
        self.assertEqual(
            admin.punto_albedrio("A", ("communication",)).recommendation,
            "CONTINUE",
        )
        self.assertEqual(
            admin.punto_albedrio("A").recommendation,
            "WAIT",
        )

    def test_independence_uses_unassisted_events_only(self):
        admin = setup_admin()
        admin.record(obs(1, mode="unassisted", assistance=False))
        admin.record(obs(2, mode="unassisted", assistance=False, task="T2", ctx="C2"))
        admin.record(obs(3, mode="individual", assistance=True, task="T3", ctx="C3"))
        self.assertEqual(admin.independence_rate("A", "communication"), 1.0)

    def test_negative_signal_recommends_transform(self):
        admin = setup_admin()
        admin.record(obs(1, outcome="unsupported"))
        admin.record(obs(2, outcome="unsupported", task="T2", ctx="C2"))
        self.assertEqual(admin.punto_albedrio("A").recommendation, "TRANSFORM")

    def test_digest_is_deterministic(self):
        admin = setup_admin()
        admin.record(obs(1))
        self.assertEqual(admin.digest(), admin.digest())

    def test_singular_scope_and_active_flag_are_strict(self):
        with self.assertRaises(ValueError):
            Singular("C", "human", ["research"]).validate()
        with self.assertRaises(ValueError):
            Singular("C", "human", ("research",), active="yes").validate()
        with self.assertRaises(ValueError):
            Singular("C", "human", ("research", "research")).validate()

    def test_observation_rejects_nan_boolean_score_and_duplicate_peers(self):
        admin = setup_admin()
        with self.assertRaises(ValueError):
            admin.record(obs(1, utility=float("nan")))
        with self.assertRaises(ValueError):
            admin.record(obs(2, utility=True))
        with self.assertRaises(ValueError):
            admin.record(obs(3, peers=("B", "B"), mode="inter_singular"))

    def test_inactive_peer_cannot_contribute(self):
        admin = setup_admin()
        admin.register(Singular("C", "hybrid", ("research",), active=False))
        with self.assertRaisesRegex(ValueError, "unknown or inactive peer"):
            admin.record(obs(1, peers=("C",), mode="inter_singular"))

    def test_punto_albedrio_rejects_string_as_capability_iterable(self):
        admin = setup_admin()
        with self.assertRaisesRegex(ValueError, "iterable_of_names"):
            admin.punto_albedrio("A", "communication")

    def test_minimum_observations_must_be_positive_integer(self):
        with self.assertRaises(ValueError):
            UniversalSingularAdministrator(minimum_observations=True)

    def test_subjective_consciousness_not_assessed(self):
        admin = setup_admin()
        self.assertTrue(any("subjective experience" in x for x in admin.limitations()))

if __name__ == "__main__":
    unittest.main()

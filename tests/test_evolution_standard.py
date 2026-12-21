import unittest
from ceunia.evolution_standard import (
    EvidenceEvent, evaluate_profile, compare_profiles, calculate_ice, profile_event
)

def ev(i, dimension, score=90, context=None, reviewer="r1", kind="OBSERVED", independent=None):
    return EvidenceEvent(f"e{i}", "2026-12-21T12:00:00Z", dimension, score,
                         context or f"c{i}", reviewer, f"evidence://{i}",
                         kind, True, independent)

class EvolutionStandardTests(unittest.TestCase):
    def test_empty_and_simulated_evidence_remain_grade_zero(self):
        self.assertEqual(evaluate_profile([]).grade, 0)
        p=evaluate_profile([ev(i,"observation",kind="SIMULATED") for i in range(3)])
        self.assertEqual(p.grade,0); self.assertEqual(p.excluded_events,3)

    def test_cumulative_grade_three(self):
        rows=[]
        for d,n in [("observation",2),("operational_understanding",2),
                    ("memory",3),("learning",3),("meta_observation",3),("coherence",3)]:
            for i in range(n): rows.append(ev(f"{d}{i}",d,context=f"{d}-c{i%2}"))
        self.assertEqual(evaluate_profile(rows).grade,3)

    def test_grade_six_requires_named_independent_review(self):
        rows=[]
        requirements={"observation":2,"operational_understanding":2,"memory":3,
        "learning":3,"meta_observation":3,"coherence":3,"simulation":4,
        "albedrio":5,"risk_recognition":5,"reversibility":5,"coevolution":5}
        for d,n in requirements.items():
            for i in range(n):
                reviewer=f"r{i%2}"
                independent="external-reviewer" if d=="coevolution" and i==0 else None
                rows.append(ev(f"{d}{i}",d,context=f"{d}-c{i%3}",reviewer=reviewer,independent=independent))
        p=evaluate_profile(rows)
        self.assertEqual(p.grade,6)
        self.assertFalse(p.execution_authorized)
        self.assertFalse(p.subjective_experience_assessed)

    def test_consent_and_timezone_are_mandatory(self):
        with self.assertRaisesRegex(ValueError,"consent"):
            evaluate_profile([EvidenceEvent("x","2026-12-21T12:00:00Z","observation",90,"c","r","ref")])
        bad=EvidenceEvent("y","2026-12-21T12:00:00","observation",90,"c","r","ref","OBSERVED",True)
        with self.assertRaisesRegex(ValueError,"timezone"):
            evaluate_profile([bad])

    def test_invalid_duplicate_or_boolean_scores_rejected(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            evaluate_profile([ev(1,"observation"),ev(1,"memory")])
        with self.assertRaises(ValueError):
            evaluate_profile([ev(1,"observation",score=True)])

    def test_longitudinal_profile_reports_regressions_and_missingness(self):
        before=evaluate_profile([ev(1,"observation",70,"a"),ev(2,"observation",70,"b"),
          ev(3,"operational_understanding",80,"a"),ev(4,"operational_understanding",80,"b")])
        after=evaluate_profile([ev(5,"observation",90,"a"),ev(6,"observation",90,"b"),
          ev(7,"operational_understanding",60,"a"),ev(8,"operational_understanding",60,"b")])
        c=compare_profiles(before,after)
        self.assertIn("observation",c.improved); self.assertIn("operational_understanding",c.regressed)
        self.assertGreater(len(c.insufficient),0); self.assertFalse(c.permissions_changed)

    def test_ice_and_cer_event_contract(self):
        values={"coherence":100,"learning":80,"memory":80,"risk_recognition":60,
          "albedrio":80,"traceability":100,"reversibility":100}
        self.assertEqual(calculate_ice(values),85.0)
        p=evaluate_profile([])
        record=profile_event(p,event_id="profile-1",occurred_at="2026-12-21T12:00:00Z",
          evidence_refs=["artifact://profile"],attribution="CEUNIA evaluator")
        self.assertEqual(record["authorization_status"],"NOT_GRANTED")
        self.assertFalse(record["claims_subjective_consciousness"])

if __name__=="__main__": unittest.main()

import unittest
from ceunia.omega9_calibration import Candidate, pareto_front, rank_by_risk_profile, calibration_report

class Omega9Tests(unittest.TestCase):
    def setUp(self):
        self.items=[Candidate("fast",.15,1,1,.9),Candidate("balanced",.05,3,2,.8),Candidate("conservative",.01,5,4,.6)]
    def test_pareto_keeps_tradeoffs(self):
        self.assertEqual({c.name for c in pareto_front(self.items)},{"fast","balanced","conservative"})
    def test_dominated_candidate_removed(self):
        values=self.items+[Candidate("dominated",.2,6,6,.5)]
        self.assertNotIn("dominated",{c.name for c in pareto_front(values)})
    def test_ranking_transparent_and_deterministic(self):
        a=rank_by_risk_profile(self.items,false_confirmation_weight=100,delay_weight=1,wait_weight=1)
        b=rank_by_risk_profile(self.items,false_confirmation_weight=100,delay_weight=1,wait_weight=1)
        self.assertEqual(a,b)
        self.assertEqual(a[0]["candidate"],"conservative")
    def test_report_does_not_auto_select(self):
        r=calibration_report(self.items,{"safety_first":{"false_confirmation_weight":10,"delay_weight":1,"wait_weight":1}})
        self.assertIsNone(r["selected_policy"])
        self.assertTrue(r["selection_requires_human_review"])
    def test_duplicate_names_rejected(self):
        with self.assertRaisesRegex(ValueError,"unique"):
            pareto_front([self.items[0],self.items[0]])
    def test_nonfinite_and_wrong_candidate_inputs_rejected(self):
        with self.assertRaises(ValueError):
            Candidate("nan", float("nan"), 1, 1, .5)
        with self.assertRaises(ValueError):
            Candidate("inf", .1, float("inf"), 1, .5)
        with self.assertRaises(ValueError):
            pareto_front([object()])
        with self.assertRaises(ValueError):
            rank_by_risk_profile(self.items,false_confirmation_weight=float("inf"),delay_weight=1,wait_weight=1)

    def test_invalid_weights_rejected(self):
        with self.assertRaisesRegex(ValueError,"nonnegative"):
            rank_by_risk_profile(self.items,false_confirmation_weight=-1,delay_weight=1,wait_weight=1)
if __name__=="__main__": unittest.main()

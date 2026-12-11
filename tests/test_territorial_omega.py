import unittest
from ceunia.territorial_omega import DotAgent, PAAction, Proposal, TerritorialEngine, Territory, demo

class TerritorialOmegaTests(unittest.TestCase):
    def setUp(self):
        self.engine = TerritorialEngine([Territory("plaza",5,"social")],
            [DotAgent("dot-1","plaza",{"social"},{"participate"},.9,1)])
    def test_continue(self):
        r=self.engine.evaluate(Proposal("dot-1","plaza","social",2,.9,.1))
        self.assertEqual(r.action,PAAction.CONTINUE); self.assertTrue(r.eligible)
    def test_permission_missing_stops(self):
        e=TerritorialEngine([Territory("plaza",5,"social")],[DotAgent("guest","plaza",{"social"},set())])
        r=e.evaluate(Proposal("guest","plaza","social"))
        self.assertEqual(r.action,PAAction.STOP); self.assertEqual(r.reason,"permission_missing")
    def test_high_risk_stops(self):
        self.assertEqual(self.engine.evaluate(Proposal("dot-1","plaza","social",risk=.8)).action,PAAction.STOP)
    def test_capacity_waits(self):
        self.assertEqual(self.engine.evaluate(Proposal("dot-1","plaza","social",participants=6)).action,PAAction.WAIT)
    def test_low_confidence_waits(self):
        self.assertEqual(self.engine.evaluate(Proposal("dot-1","plaza","social",confidence=.4)).action,PAAction.WAIT)
    def test_nonmatching_interest_cooperates(self):
        self.assertEqual(self.engine.evaluate(Proposal("dot-1","plaza","music")).action,PAAction.COOPERATE)
    def test_metrics(self):
        self.engine.evaluate(Proposal("dot-1","plaza","social"))
        self.assertEqual(self.engine.metrics()["continue"],1)
    def test_demo_is_deterministic(self):
        self.assertEqual(demo(),demo()); self.assertEqual(demo()["metrics"]["proposals"],4)
    def test_invalid_confidence_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.evaluate(Proposal("dot-1","plaza","social",confidence=1.2))

if __name__ == "__main__":
    unittest.main()

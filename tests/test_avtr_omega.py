import unittest
from ceunia.avtr_omega import PAAction, RouteOption, evaluate_routes, to_record

class AVTROmegaTests(unittest.TestCase):
    def test_empty_inputs_wait(self):
        r = evaluate_routes([])
        self.assertEqual(r.action, PAAction.WAIT)
        self.assertIsNone(r.selected_route_id)

    def test_all_routes_above_risk_floor_stop(self):
        r = evaluate_routes([RouteOption("A", 10, 500, .9), RouteOption("B", 12, 450, .8)])
        self.assertEqual(r.action, PAAction.STOP)

    def test_clear_best_route_is_advisory_continue(self):
        r = evaluate_routes([RouteOption("best", 10, 400, .05, .99), RouteOption("slow", 30, 900, .20, .99)])
        self.assertEqual(r.selected_route_id, "best")
        self.assertEqual(r.action, PAAction.CONTINUE)
        self.assertTrue(r.requires_human_confirmation)
        self.assertTrue(r.advisory_only)

    def test_close_options_trigger_review(self):
        r = evaluate_routes([RouteOption("A", 10, 500, .10, .95), RouteOption("B", 10.2, 505, .10, .95)])
        self.assertEqual(r.action, PAAction.REVIEW)

    def test_low_confidence_triggers_review(self):
        r = evaluate_routes([RouteOption("A", 10, 500, .10, .40), RouteOption("B", 30, 900, .20, .95)])
        self.assertEqual(r.action, PAAction.REVIEW)

    def test_inaccessible_route_excluded(self):
        r = evaluate_routes([RouteOption("blocked", 1, 1, .01, 1, False),
                             RouteOption("open", 15, 600, .10, .95),
                             RouteOption("slow", 40, 1000, .25, .95)])
        self.assertNotIn("blocked", r.scores)
        self.assertEqual(r.selected_route_id, "open")

    def test_invalid_risk_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_routes([RouteOption("bad", 10, 500, 1.5)])

    def test_record_shape(self):
        r = to_record(evaluate_routes([RouteOption("A", 10, 500, .1, .99), RouteOption("B", 30, 900, .2, .99)]))
        self.assertEqual(r["action"], "CONTINUE")
        self.assertTrue(r["advisory_only"])

if __name__ == "__main__":
    unittest.main()

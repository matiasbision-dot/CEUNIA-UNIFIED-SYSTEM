import unittest
from datetime import datetime, timedelta, timezone
from ceunia.drift_monitor import DriftPolicy, ForecastDriftMonitor

class DriftTests(unittest.TestCase):
    def setUp(self):
        self.start=datetime(2026,12,1,tzinfo=timezone.utc)
        self.monitor=ForecastDriftMonitor(policy=DriftPolicy(window_size=3,min_relative_increase=.5,min_absolute_increase=10))
    def add(self,i,error,baseline=None):
        return self.monitor.add_settled({"forecast_id":f"f{i}","observed_at":(self.start+timedelta(minutes=i)).isoformat(),
            "absolute_error":error,"baseline_absolute_error":error+2 if baseline is None else baseline})
    def test_insufficient_history(self):
        for i in range(5): result=self.add(i,2)
        self.assertEqual(result["status"],"INSUFFICIENT_HISTORY"); self.assertFalse(result["drift_detected"])
    def test_detects_drift_and_only_recommends_review(self):
        for i in range(3): self.add(i,10)
        for i,v in enumerate((30,35,40),3): result=self.add(i,v)
        self.assertTrue(result["drift_detected"]); self.assertEqual(result["recommendation"],"PAUSE_AND_REQUEST_HUMAN_REVIEW")
        self.assertEqual(result["execution"],"NOT_EXECUTED"); self.assertFalse(result["model_updated"])
        self.assertEqual(result["permission_change"],"NONE")
    def test_zero_reference_baseline_holds_instead_of_reporting_no_drift(self):
        for i in range(3):
            self.add(i, 0)
        result = None
        for i, value in enumerate((20, 20, 20), 3):
            result = self.add(i, value)
        self.assertEqual(result["status"], "RELATIVE_CHANGE_UNDEFINED_ZERO_REFERENCE")
        self.assertIsNone(result["relative_increase"])
        self.assertFalse(result["drift_detected"])
        self.assertEqual(result["recommendation"], "HOLD_AND_GATHER_MORE_OBSERVATIONS")

    def test_stable_errors_do_not_flag(self):
        for i in range(6): result=self.add(i,10)
        self.assertFalse(result["drift_detected"])
    def test_baseline_is_context_not_trigger(self):
        for i in range(3): self.add(i,10,100)
        for i in range(3,6): result=self.add(i,10,1)
        self.assertFalse(result["drift_detected"]); self.assertEqual(result["recent_model_vs_baseline"],"MODEL_WORSE_THAN_BASELINE")
    def test_timestamp_validation(self):
        with self.assertRaisesRegex(ValueError,"timezone_aware"):
            self.monitor.add_settled({"forecast_id":"x","observed_at":"2026-12-01T00:00:00","absolute_error":1,"baseline_absolute_error":1})
        self.add(1,1)
        with self.assertRaisesRegex(ValueError,"chronological"): self.add(0,1)
    def test_invalid_error(self):
        with self.assertRaisesRegex(ValueError,"finite_nonnegative"):
            self.monitor.add_settled({"forecast_id":"x","observed_at":self.start.isoformat(),"absolute_error":float("nan"),"baseline_absolute_error":1})
    def test_history_bounded(self):
        for i in range(10): self.add(i,10)
        self.assertEqual(self.monitor.history_size,6)
if __name__=="__main__": unittest.main()

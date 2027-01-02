import unittest
from datetime import datetime,timezone,timedelta
from predictive_calibration import evaluate
class PredictiveTests(unittest.TestCase):
    def test_empty(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r=evaluate("ETH/BTC","MN","SELL","EXTREME_PIVOT","v1",[],t-timedelta(days=1),t)
        self.assertEqual(len(r["reports"]),7)
        self.assertTrue(all(not x["research_eligible"] and x["probability"] is None for x in r["reports"].values()))
        self.assertFalse(r["promotion_allowed"])

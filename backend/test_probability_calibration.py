import unittest
from datetime import datetime,timedelta,timezone
from probability_calibration import calibrate
class CalibrationTests(unittest.TestCase):
    def test_holdout(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[{"id":i,"scope":"ETH/USD|M1|BUY|PIVOT|TP1","origin":t+timedelta(days=i),"outcome_available_at":t+timedelta(days=i+1),"probability":.85,"outcome":int(i%2==0)} for i in range(50)]
        x=calibrate(rows,rows[0]["scope"],t+timedelta(days=31),t+timedelta(days=50))
        self.assertEqual(x["bins"][8]["estimate"],.5)
        self.assertEqual(x["covered_samples"],19)
        self.assertLess(x["calibrated_brier"],x["raw_brier"])
        self.assertIsNone(x["confidence"])
        self.assertEqual(calibrate(rows,rows[0]["scope"],t+timedelta(days=31),t+timedelta(days=50),min_bin=40)["covered_samples"],0)

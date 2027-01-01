import unittest
from datetime import datetime,timedelta,timezone
from ensemble_calibration import calibrate,apply
class CalibrationTests(unittest.TestCase):
    def test_calibration(self):
        t=datetime(2025,1,1,tzinfo=timezone.utc);s={"market":"ETH/BTC","timeframe":"H4","side":"SELL","strategy":"PIVOT","outcome":"ENTRY"}
        rows=[{"scope":s,"version":"ensemble-v1","origin":t+timedelta(days=i),"outcome_available_at":t+timedelta(days=i,hours=1),"probability":.85,"outcome":i%2,"out_of_sample":True} for i in range(80)]
        end=t+timedelta(days=81)
        r=calibrate(s,"ensemble-v1",rows,t+timedelta(days=40),end)
        self.assertEqual(r["covered_samples"],40)
        self.assertAlmostEqual(apply(r,s,"ensemble-v1",.85,end),.5)
        self.assertLess(r["calibrated_brier"],r["raw_brier"])
        self.assertIsNone(apply(r,s,"other",.85,end))
        self.assertIsNone(apply(r,s,"ensemble-v1",.85,t))
        self.assertIsNone(apply(r,s,"ensemble-v1",.2,end))

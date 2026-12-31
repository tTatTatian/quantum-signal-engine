import unittest
from datetime import datetime,timedelta,timezone
from model_drift import monitor
class DriftTests(unittest.TestCase):
    def test_degradation(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[{"id":i,"scope":"ETH/USD|M1|BUY|PIVOT|TP1","version":"v1","origin":t+timedelta(days=i),"outcome_available_at":t+timedelta(days=i,hours=1),"probability":.8,"outcome":int(i<50),"net_r":1 if i<50 else -1} for i in range(100)]
        x=monitor(rows,rows[0]["scope"],"v1",t+timedelta(days=100))
        self.assertTrue(x["retraining_eligible"])
        self.assertEqual(len(x["drift_reasons"]),2)
        self.assertFalse(x["promotion_allowed"])
        self.assertEqual(monitor(rows,rows[0]["scope"],"v1",t+timedelta(days=50))["status"],"UNAVAILABLE")

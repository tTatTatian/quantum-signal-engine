import unittest
from datetime import datetime,timedelta,timezone
from ml_baseline import train,predict
class BaselineTests(unittest.TestCase):
    def test_train(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[{"origin":t+timedelta(days=i),"outcome_available_at":t+timedelta(days=i,hours=1),"x":[float(i%2)],"y":i%2} for i in range(80)]
        x=train(rows,t+timedelta(days=60))
        self.assertLess(x["brier"],x["baseline_brier"])
        self.assertGreater(predict(x["model"],[1]),predict(x["model"],[0]))
        self.assertEqual(x["model"]["mean"],[.5])
        self.assertFalse(x["promotion_allowed"])

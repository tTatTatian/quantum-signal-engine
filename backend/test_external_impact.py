import unittest
from datetime import datetime,timezone,timedelta
from external_impact import study
class ImpactTests(unittest.TestCase):
    def test_empty(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r=study("ETH/USD","MN",[],[],t,t+timedelta(days=1))
        self.assertEqual(r["results"],[])
        self.assertFalse(r["predictive_weight_authorized"])
        self.assertEqual(r["signal"],"WAIT")

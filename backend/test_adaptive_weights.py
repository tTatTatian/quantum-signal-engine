import unittest
from datetime import datetime,timezone,timedelta
from adaptive_weights import propose
class WeightTests(unittest.TestCase):
    def test_weights(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        p={"market":"ETH/USD","timeframe":"MN","side":"BUY","strategy":"PIVOT","available_at":t,"mean_net_r":.5,"drawdown_r":2,"samples":60,"folds":5,"out_of_sample":True,"drift":False,"degradation":False}
        rows=[p,{**p,"strategy":"MOMENTUM","mean_net_r":.25},{**p,"strategy":"BREAKOUT","drift":True},{**p,"strategy":"OTHER","available_at":t+timedelta(days=1)}]
        x=propose("ETH/USD","MN","BUY",rows,t)
        self.assertAlmostEqual(x["proposed_weights"]["PIVOT"],2/3)
        self.assertEqual(x["excluded"]["BREAKOUT"],"REVIEW_REQUIRED")
        self.assertNotIn("OTHER",x["proposed_weights"])
        self.assertFalse(x["promotion_allowed"])

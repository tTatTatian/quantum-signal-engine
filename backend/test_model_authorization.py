import unittest
from datetime import datetime,timedelta,timezone
from model_authorization import assess
class AuthorizationTests(unittest.TestCase):
    def test_gate(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc);s={"market":"ETH/USD","timeframe":"H4","side":"BUY","strategy":"PIVOT","outcome":"ENTRY"}
        base={"scope":s,"version":"v1","available_at":t,"expires_at":t+timedelta(days=1)}
        e={k:{**base,**v} for k,v in {"performance":{"out_of_sample":True,"folds":5,"samples":100,"mean_net_r":.2,"costs_included":True},"calibration":{"coverage":.9,"covered_samples":100,"calibrated_brier":.15,"baseline_brier":.25},"stability":{"positive_fold_fraction":.8,"degradation":False},"drift":{"drift":False,"monitoring_ready":True},"external":{"coverage":1,"contradiction":False,"high_risk":False}}.items()}
        self.assertEqual(assess(s,"v1",e,t)["status"],"RESEARCH_ELIGIBLE")
        self.assertFalse(assess(s,"v1",e,t)["operational_authorized"])
        self.assertEqual(assess(s,"v1",{},t)["status"],"BLOCKED")
        e["drift"]["drift"]=True
        self.assertEqual(assess(s,"v1",e,t)["status"],"BLOCKED")

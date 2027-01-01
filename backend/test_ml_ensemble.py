import unittest
from datetime import datetime,timedelta,timezone
from ml_ensemble import combine
class EnsembleTests(unittest.TestCase):
    def test_gate(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc);s={"market":"ETH/USD","timeframe":"MN","side":"BUY","outcome":"ENTRY"}
        a={"scope":s,"algorithm":"logistic","observed_at":t,"expires_at":t+timedelta(days=1),"validation_available_at":t,"probability":.7,"brier":.15,"baseline_brier":.25,"calibrated":True,"out_of_sample":True,"drift":False,"samples":200,"folds":5}
        b={**a,"algorithm":"lightgbm","probability":.8}
        self.assertAlmostEqual(combine(s,[a,b],t)["probability"],.75)
        self.assertEqual(combine(s,[a,{**b,"probability":.2}],t)["status"],"DISAGREEMENT")
        self.assertEqual(combine(s,[a,{**b,"drift":True}],t)["status"],"INSUFFICIENT_MODELS")
        self.assertEqual(combine(s,[a,b],t)["signal"],"WAIT")

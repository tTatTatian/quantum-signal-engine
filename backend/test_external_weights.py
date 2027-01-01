import unittest
from datetime import datetime,timezone,timedelta
from external_weights import propose
class WeightTests(unittest.TestCase):
    def test_gate(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r={"market":"ETH/USD","timeframe":"MN","group":"news","available_at":t,"expires_at":t+timedelta(days=1),"out_of_sample":True,"paired_ablation":True,"costs_included":True,"point_in_time_verified":True,"drift":False,"contradiction":False,"samples":100,"folds":5,"net_r_improvement":.2,"brier_improvement":.03}
        self.assertEqual(propose("ETH/USD","MN",[r],t)["proposed_weights"],{"news":1.0})
        self.assertEqual(propose("ETH/USD","MN",[{**r,"drift":True}],t)["proposed_weights"],{})
        self.assertFalse(propose("ETH/USD","MN",[],t)["promotion_allowed"])

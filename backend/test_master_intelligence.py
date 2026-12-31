import unittest
from datetime import datetime,timezone
from master_intelligence import fuse
class FusionTests(unittest.TestCase):
    def test_fusion(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        a={"market":"ETH/USD","timeframe":"MN","as_of":t.isoformat(),"research_score":.8,"coverage":1,"directional_coverage":1}
        x=fuse("ETH/USD","MN",a,a,t)
        self.assertEqual(x["scenario"],"BULLISH_CANDIDATE")
        self.assertEqual(x["signal"],"WAIT")
        self.assertIn("CROSS_DOMAIN_CONTRADICTION",fuse("ETH/USD","MN",a,{**a,"research_score":-.8},t)["blocked_reasons"])
        self.assertIsNone(fuse("ETH/USD","MN",a,{**a,"market":"ETH/BTC"},t)["research_score"])
        self.assertIsNone(fuse("ETH/USD","MN",a,{**a,"risk_groups":["calendar"]},t)["research_score"])

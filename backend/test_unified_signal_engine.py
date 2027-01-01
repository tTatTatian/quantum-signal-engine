import unittest
from datetime import datetime,timedelta,timezone
from unified_signal_engine import evaluate
class UnifiedTests(unittest.TestCase):
    def test_missing_models(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        snap={"market":"ETH/USD","timeframe":"H4","as_of":t.isoformat(),"coverage":1,"research_score":.8,"directional_coverage":1}
        plans=[{"side":s,"type":"MOMENTUM","entry_zone":[99,101],"stop":95 if s=="BUY" else 105,"exit_targets":[110] if s=="BUY" else [90],"expires_at":(t+timedelta(days=1)).isoformat()} for s in ("BUY","SELL")]
        r=evaluate("ETH/USD","H4",snap,snap,plans,[],100,2,[],t)
        self.assertEqual(len(r["buy"]),1)
        self.assertEqual(len(r["sell"]),1)
        self.assertIsNone(r["buy"][0]["predictive_outcomes"]["ENTRY"]["probability"])
        self.assertEqual(r["signal"],"WAIT")
        self.assertFalse(r["operational_authorized"])

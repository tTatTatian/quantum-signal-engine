import unittest
from datetime import datetime,timedelta,timezone
from master_entries import integrate
class EntryFusionTests(unittest.TestCase):
    def test_stability(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        m={"market":"ETH/USD","timeframe":"MN","as_of":t.isoformat(),"scenario":"BULLISH_CANDIDATE"}
        p={"side":"BUY","type":"PIVOT","entry_zone":[99,101],"stop":95,"exit_targets":[110],"expires_at":(t+timedelta(days=1)).isoformat()}
        z={"side":"BUY","low":98,"high":100}
        events=[{"event":"CREATED","zone":z}]
        result=integrate(m,[p],events,t)["plans"][0]
        self.assertEqual(result["fusion_status"],"RESEARCH_CANDIDATE")
        self.assertEqual(result["entry_zone"],[99,101])
        self.assertEqual(result["signal"],"WAIT")
        self.assertEqual(integrate(m,[p],events+[{"event":"INVALIDATED","zone":z}],t)["plans"][0]["fusion_status"],"BLOCKED")
        sell={**p,"side":"SELL","type":"MOMENTUM","stop":105,"exit_targets":[90]}
        self.assertEqual(integrate({**m,"scenario":"BEARISH_CANDIDATE"},[sell],[],t)["plans"][0]["fusion_status"],"RESEARCH_CANDIDATE")

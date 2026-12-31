import unittest
from datetime import datetime,timedelta,timezone
from entry_ranking import rank
class RankingTests(unittest.TestCase):
    def test_cost_and_scope(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        p={"side":"BUY","type":"MOMENTUM","entry_zone":[99,100],"stop":95,"exit_targets":[110],"expires_at":(t+timedelta(days=1)).isoformat(),"fusion_status":"RESEARCH_CANDIDATE"}
        q={**p,"side":"SELL","entry_zone":[100,101],"stop":105,"exit_targets":[90]}
        rows=rank([p,q],100,2,t)
        self.assertAlmostEqual(rows[0]["ranking_score"],rows[1]["ranking_score"])
        self.assertIsNone(rank([p],100,2,t,cost_bps=500)["ranking_score"] if False else rank([p],100,2,t,cost_bps=500)[0]["ranking_score"])
        self.assertIsNone(rank([{**p,"fusion_status":"BLOCKED"}],100,2,t)[0]["ranking_score"])
        self.assertEqual(rows[0]["signal"],"WAIT")

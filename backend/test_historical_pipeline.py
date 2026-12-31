import unittest
from unittest.mock import patch
from datetime import datetime,timedelta,timezone
from candles import Candle
from historical_pipeline import replay
class ReplayTests(unittest.TestCase):
    def test_prefix(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100,101,99,100) for i in range(20)]
        seen=[]
        def plans(m,f,c,origin):
            self.assertTrue(all(x.end<=origin for x in c))
            seen.append(len(c))
            return {"plans":[]}
        with patch("historical_pipeline.research_plans",side_effect=plans):
            x=replay("ETH/USD","M1",rows,rows[18].end,warmup=15)
        self.assertEqual(seen,[15,16,17,18])
        self.assertEqual(x["outcomes"],[])

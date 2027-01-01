import unittest
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
from candles import Candle
from ml_replay import replay
class ReplayTests(unittest.TestCase):
    def test_join(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100,101,99,100) for i in range(40)]
        def plans(m,f,cs,origin):
            self.assertEqual(cs[-1].end,origin)
            return {"plans":[{"side":"BUY","type":"PIVOT"}]}
        def sim(p,cs,origin,as_of,**kw):
            self.assertGreaterEqual(cs[0].start,origin)
            return {"complete":True,"filled":False,"outcome_available_at":cs[0].end}
        with patch("ml_replay.research_plans",side_effect=plans),patch("ml_replay.simulate",side_effect=sim):
            x=replay("ETH/USD","M1",rows,[],rows[-1].end,["rsi"],warmup=35)
        self.assertEqual(x["snapshots"],5)
        self.assertEqual(x["labels"],5)
        self.assertEqual(len(x["datasets"][0]["manifest"]["rows"]),4)
        self.assertFalse(x["training_authorized"])

import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from strategy_confirmation import evaluate_plan
class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.t=datetime(2026,1,1,tzinfo=timezone.utc)
        self.rows=[Candle(self.t+timedelta(minutes=i),self.t+timedelta(minutes=i+1),100+i%13,103+i%13,99+i%13,102+i%13) for i in range(100)]
        self.plan={"side":"BUY","type":"BREAKOUT","reference_entry":108,"entry_zone":[107,109],"stop":90,"expires_at":self.rows[-1].end.isoformat()}
    def test_future_excluded(self):
        t=self.rows[79].end
        self.assertEqual(evaluate_plan(self.plan,self.rows,t,t),evaluate_plan(self.plan,self.rows[:80],t,t))
    def test_expired(self):
        t=self.rows[-1].end
        self.assertEqual(evaluate_plan(self.plan,self.rows,t,t)["status"],"EXPIRED")
    def test_research_only(self):
        x=evaluate_plan(self.plan,self.rows,self.rows[69].end,self.rows[-1].end)
        self.assertEqual(x["signal"],"WAIT")
        self.assertIsNone(x["confidence"])
    def test_stop_first(self):
        p={**self.plan,"stop":120}
        self.assertEqual(evaluate_plan(p,self.rows,self.rows[79].end,self.rows[-1].end)["status"],"INVALIDATED")

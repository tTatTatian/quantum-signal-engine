import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from strategy_engine import CONFIGS,research_plans
class StrategyTests(unittest.TestCase):
    def test_configs(self):
        self.assertEqual(len(CONFIGS),27)
        self.assertEqual(len({id(x) for x in CONFIGS.values()}),27)
    def test_plans(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%13,103+i%13,99+i%13,102+i%13) for i in range(100)]
        a=research_plans("ETH/USD","M1",rows,rows[-1].end)
        self.assertTrue(a["plans"])
        for p in a["plans"]:
            self.assertIsNone(p["confidence"])
            self.assertEqual(p["status"],"AWAITING_CONFIRMATION")
            lo,hi=p["entry_zone"]
            if p["side"]=="BUY":self.assertLess(p["stop"],lo);self.assertGreater(min(p["exit_targets"]),hi)
            else:self.assertGreater(p["stop"],hi);self.assertLess(max(p["exit_targets"]),lo)
        self.assertEqual(research_plans("ETH/USD","M1",rows,rows[79].end),research_plans("ETH/USD","M1",rows[:80],rows[79].end))
    def test_empty(self):
        self.assertEqual(research_plans("EUR/USD","MN",[],datetime.now(timezone.utc))["status"],"UNAVAILABLE")

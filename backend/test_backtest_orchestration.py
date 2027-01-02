import unittest
from datetime import datetime,timezone,timedelta
from backtest_orchestration import run
class BacktestTests(unittest.TestCase):
    def test_empty(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r=run("ETH/USD","MN",[],t,t-timedelta(days=1))
        self.assertEqual(r["results"],[])
        self.assertFalse(r["promotion_allowed"])

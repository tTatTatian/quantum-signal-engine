import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from market_intelligence import regime,ichimoku,fibonacci,liquidity_sweeps,cci,williams_r
class IntelligenceTests(unittest.TestCase):
    def setUp(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        self.rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%11,102+i%11,99+i%11,101+i%11) for i in range(100)]
    def test_prefix(self):
        for f in (regime,ichimoku,liquidity_sweeps,cci,williams_r):
            self.assertEqual(f(self.rows)[:60],f(self.rows[:60]))
    def test_fib(self):
        self.assertEqual(fibonacci(100,200)["buy_retracement"]["0.5"],150)
    def test_ichimoku(self):
        self.assertIsNone(ichimoku(self.rows)[50]["span_b_unshifted"])
        self.assertIsNotNone(ichimoku(self.rows)[51]["span_b_unshifted"])
    def test_williams_bounds(self):
        self.assertTrue(all(-100<=x<=0 for x in williams_r(self.rows) if x is not None))

import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from advanced_indicators import wma,hma,roc,keltner,dmi,supertrend
from market_structure import confirmed_pivots,structure
class AdvancedTests(unittest.TestCase):
    def setUp(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        self.rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%9,102+i%9,99+i%9,101+i%9) for i in range(80)]
    def test_wma(self):self.assertAlmostEqual(wma([1,2,3],3)[-1],14/6)
    def test_roc(self):self.assertEqual(roc([1,2],1)[-1],100)
    def test_prefix(self):
        x=[c.close for c in self.rows]
        for f in (hma,roc):self.assertEqual(f(x)[:50],f(x[:50]))
        for f in (keltner,supertrend,structure):self.assertEqual(f(self.rows)[:50],f(self.rows[:50]))
        self.assertEqual(tuple(x[:50] for x in dmi(self.rows)),dmi(self.rows[:50]))
    def test_dmi_length(self):
        for n in (0,1,5,14,15,80):
            self.assertTrue(all(len(x)==n for x in dmi(self.rows[:n])))
    def test_pivot_confirmation(self):
        for e in confirmed_pivots(self.rows):self.assertEqual(e["confirmed_index"]-e["pivot_index"],3)

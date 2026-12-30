import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from cycle_intelligence import cycle_phases,volume_divergence,wave_candidates,regime_weights
class CycleTests(unittest.TestCase):
    def setUp(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        self.rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%13,103+i%13,99+i%13,102+i%13,100-i) for i in range(90)]
    def test_prefix(self):
        self.assertEqual(cycle_phases(self.rows)[:60],cycle_phases(self.rows[:60]))
        for f in (wave_candidates,lambda c:volume_divergence(c,"traded")):
            self.assertEqual([x for x in f(self.rows) if x["confirmed_index"]<60],f(self.rows[:60]))
    def test_volume_guard(self):
        self.assertEqual(volume_divergence(self.rows,"tick"),[])
    def test_weights(self):
        for r in ("TRENDING","RANGING","TRANSITION"):
            self.assertAlmostEqual(sum(regime_weights(r).values()),1)
        self.assertIsNone(regime_weights("UNKNOWN"))

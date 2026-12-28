import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from price_zones import classical_pivots,fair_value_gaps,supply_demand,order_block_proxy,anchored_vwap,volume_profile_proxy
class ZoneTests(unittest.TestCase):
    def setUp(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        self.rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%11,102+i%11,99+i%11,101+i%11,2) for i in range(80)]
    def test_pivots(self):
        self.assertIsNone(classical_pivots(self.rows)[0])
        self.assertAlmostEqual(classical_pivots(self.rows)[1]["P"],302/3)
    def test_prefix(self):
        self.assertEqual(classical_pivots(self.rows)[:50],classical_pivots(self.rows[:50]))
        for f,key in ((fair_value_gaps,"index"),(supply_demand,"confirmed_index"),(order_block_proxy,"confirmed_index")):
            self.assertEqual([e for e in f(self.rows) if e[key]<50],f(self.rows[:50]))
    def test_volume_guard(self):
        self.assertTrue(all(x is None for x in anchored_vwap(self.rows)))
        self.assertIsNone(volume_profile_proxy(self.rows))
    def test_volume(self):
        self.assertAlmostEqual(anchored_vwap(self.rows,volume_kind="traded")[0],302/3)
        p=volume_profile_proxy(self.rows,volume_kind="traded")
        self.assertLessEqual(p["val"],p["poc"])
        self.assertLessEqual(p["poc"],p["vah"])

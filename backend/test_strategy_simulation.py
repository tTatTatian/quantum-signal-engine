import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from strategy_simulation import simulate
class SimulationTests(unittest.TestCase):
    def test_stop_first(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        p={"side":"BUY","entry_zone":[99,100],"stop":95,"exit_targets":[110,115,120],"expires_at":(t+timedelta(minutes=3)).isoformat()}
        rows=[Candle(t,t+timedelta(minutes=1),101,102,99,101),Candle(t+timedelta(minutes=1),t+timedelta(minutes=2),101,125,94,110)]
        self.assertFalse(simulate(p,rows,t,t+timedelta(minutes=1))["complete"])
        x=simulate(p,rows,t,t+timedelta(minutes=2))
        self.assertTrue(x["stopped"])
        self.assertEqual(x["targets_hit"],[])
        self.assertLess(x["net_r"],-1)

import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from partial_exit_simulation import manage
class PartialTests(unittest.TestCase):
    def test_partial(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),o,h,l,c) for i,(o,h,l,c) in enumerate([(100,101,99,100),(100,111,99,108),(108,109,98,100)])]
        x=manage(rows,0,"BUY",100,95,[110,120,130],rows[-1].end)
        self.assertTrue(x["complete"])
        self.assertEqual([e["reason"] for e in x["events"]],["TP1","STOP"])
        self.assertAlmostEqual(x["events"][1]["price"],100)
        self.assertGreater(x["realized_net_r"],0)

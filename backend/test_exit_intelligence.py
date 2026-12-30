import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from exit_intelligence import evaluate_exit
class ExitTests(unittest.TestCase):
    def test_stop_first(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t,t+timedelta(minutes=1),100,101,99,100),Candle(t+timedelta(minutes=1),t+timedelta(minutes=2),100,120,80,100)]
        for side,stop,targets in (("BUY",90,[110]),("SELL",110,[90])):
            x=evaluate_exit(rows,0,side,100,stop,targets)
            self.assertEqual(x["events"][0]["type"],"STOP")
            self.assertEqual(len(x["events"]),1)
    def test_time_exit(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100,101,99,100) for i in range(10)]
        x=evaluate_exit(rows,0,"BUY",100,90,[120],max_bars=3)
        self.assertEqual(x["events"][-1]["type"],"TIME_EXIT")
        self.assertEqual(x["events"][-1]["index"],3)

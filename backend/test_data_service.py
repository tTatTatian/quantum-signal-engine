import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from data_service import freshness
class DataTests(unittest.TestCase):
    def test_freshness(self):
        t=datetime(2026,12,28,12,tzinfo=timezone.utc)
        c=Candle(t-timedelta(minutes=1),t,1,2,1,2)
        self.assertEqual(freshness([c],"M1",t),"FRESH")
        self.assertEqual(freshness([c],"M1",t+timedelta(minutes=1)),"STALE")
        self.assertEqual(freshness([],"M1",t),"UNAVAILABLE")

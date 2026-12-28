import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from store import CandleStore
from reliability import CachedProvider
from forex_session import regular_fx_open
class ReliabilityTests(unittest.TestCase):
    def test_store(self):
        s=CandleStore(":memory:")
        t=datetime(2026,12,28,tzinfo=timezone.utc)
        c=Candle(t,t+timedelta(minutes=1),1,2,1,2)
        s.put("test","ETH/BTC","M1",[c,c])
        self.assertEqual(s.get("test","ETH/BTC","M1"),[c])
        s.close()
    def test_cache(self):
        calls=[]
        p=CachedProvider(lambda *a: calls.append(a) or [1],min_interval=0)
        self.assertEqual(p.get("ETH/BTC","M1"),[1])
        self.assertEqual(p.get("ETH/BTC","M1"),[1])
        self.assertEqual(len(calls),1)
    def test_fx(self):
        self.assertFalse(regular_fx_open(datetime(2026,12,26,12,tzinfo=timezone.utc)))
        self.assertTrue(regular_fx_open(datetime(2026,12,28,12,tzinfo=timezone.utc)))

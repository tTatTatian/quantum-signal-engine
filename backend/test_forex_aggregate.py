import unittest
from datetime import datetime,timezone,timedelta
from candles import Candle
from forex_session import regular_fx_open
from forex_aggregate import aggregate_fx
class ForexAggregationTest(unittest.TestCase):
    def test_week(self):
        start=datetime(2026,1,5,tzinfo=timezone.utc);end=start+timedelta(days=7);minute=timedelta(minutes=1)
        rows=[Candle(t,t+minute,1.1,1.2,1.,1.1) for i in range(10080) if regular_fx_open(t:=start+i*minute)]
        self.assertEqual(len(aggregate_fx(rows,"W1",end)),1)
        self.assertEqual(aggregate_fx(rows[1:],"W1",end),[])

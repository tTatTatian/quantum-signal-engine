import unittest
from datetime import datetime,timedelta,timezone
from event_intelligence import Event,event_context,liquidity_change
class EventTests(unittest.TestCase):
    def test_point_in_time(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        a=Event("1","official",t,t+timedelta(minutes=10),"CPI",("EUR/USD",),3)
        b=Event("1","official",t+timedelta(minutes=10),a.event_at,"CPI",a.markets,3,4,3,1)
        x=event_context([a,b],"EUR/USD",t)
        self.assertTrue(x["high_event_risk"])
        self.assertIsNone(x["events"][0]["standardized_surprise"])
        self.assertEqual(event_context([a,b],"EUR/USD",b.observed_at)["events"][0]["standardized_surprise"],1)
        self.assertFalse(event_context([a,b],"ETH/BTC",t)["high_event_risk"])
    def test_liquidity(self):
        self.assertTrue(liquidity_change(100,40)["withdrawal_candidate"])
        self.assertEqual(liquidity_change(100,40)["intent"],"UNKNOWN")

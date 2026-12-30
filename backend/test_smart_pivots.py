import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from smart_pivots import smart_pivot_events
class SmartPivotTests(unittest.TestCase):
    def test_causal_and_frozen(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%15,102+i%15,99+i%15,101+i%15) for i in range(150)]
        events=smart_pivot_events(rows)
        self.assertEqual([e for e in events if e["index"]<100],smart_pivot_events(rows[:100]))
        self.assertTrue(any(e["event"]=="CREATED" for e in events))
        active={}
        for e in events:
            z=e["zone"];side=z["side"]
            if e["event"]=="CREATED":
                self.assertNotIn(side,active);active[side]=z
                self.assertGreaterEqual(e["index"],z["pivot_index"]+3)
                self.assertIsNone(z["confidence"])
            else:
                self.assertEqual(active.pop(side),z)

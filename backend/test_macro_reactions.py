import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from macro_reactions import reaction,summarize
class ReactionTests(unittest.TestCase):
    def test_completed_window(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i,102+i,99+i,101+i) for i in range(12)]
        event=t+timedelta(minutes=5,seconds=30)
        self.assertEqual(reaction(rows,event,t+timedelta(minutes=8))["status"],"UNAVAILABLE")
        result=reaction(rows,event,t+timedelta(minutes=12))
        self.assertEqual(result["status"],"OBSERVED_HISTORICAL")
        self.assertEqual(result["outcome_available_at"],(t+timedelta(minutes=11)).isoformat())
        self.assertEqual(summarize([result],t+timedelta(minutes=10))["samples"],0)

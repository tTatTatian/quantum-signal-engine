import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from ml_features import snapshot
class FeatureTests(unittest.TestCase):
    def test_prefix(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i,102+i,99+i,101+i) for i in range(50)]
        cutoff=rows[39].end
        self.assertEqual(snapshot(rows,cutoff),snapshot(rows[:40],cutoff))
        self.assertEqual(snapshot(rows,cutoff)["features"]["rsi"],100)
        self.assertIsNone(snapshot(rows[:1],rows[0].end)["features"]["rsi"])

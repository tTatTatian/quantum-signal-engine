import unittest,tempfile
from datetime import datetime,timezone,timedelta
from pathlib import Path
from candles import Candle
from historical_sync import sync
class SyncTests(unittest.TestCase):
    def test_incremental(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        def c(i):
            a=t+timedelta(minutes=i)
            return Candle(a,a+timedelta(minutes=1),10,11,9,10,1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"history.db"
            for rows in ([c(0),c(2)],[c(1),c(2)]):
                r=sync(p,"ETH/USD","M1",t+timedelta(minutes=3),crypto=lambda *a:rows)
            self.assertEqual(r["stored_window"],3)
            self.assertEqual(r["gaps"],[])
            self.assertFalse(r["training_authorized"])

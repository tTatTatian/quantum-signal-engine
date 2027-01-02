import unittest,tempfile
from pathlib import Path
from datetime import datetime,timezone
from historical_data import acquire
class HistoricalDataTests(unittest.TestCase):
    def test_month(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv"
            p.write_text("start,open,high,low,close,volume\n2024-02-01T00:00:00+00:00,10,12,9,11,20\n2024-03-01T00:00:00+00:00,11,13,10,12,21\n")
            r=acquire(p,"fixture","ETH/USD","MN",datetime(2024,3,15,tzinfo=timezone.utc))
            self.assertEqual(len(r["candles"]),1)
            self.assertEqual((r["candles"][0].end-r["candles"][0].start).days,29)
            self.assertEqual(r["manifest"]["excluded_open_or_future"],1)
            self.assertFalse(r["manifest"]["training_authorized"])

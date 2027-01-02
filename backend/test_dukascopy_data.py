import unittest,lzma,struct
from datetime import datetime,timezone
from dukascopy_data import parse
class DukascopyTest(unittest.TestCase):
    def test_bid_candle(self):
        day=datetime(2026,1,2,tzinfo=timezone.utc)
        row=parse(lzma.compress(struct.pack(">5If",60,110000,110010,109990,110020,5)),day)[0]
        self.assertEqual(row.start.minute,1)
        self.assertEqual(row.high,1.1002)
        self.assertEqual(row.low,1.0999)
        self.assertIsNone(row.volume)

import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from confluence import adaptive_bands,adaptive_exhaustion,confluence
class ConfluenceTests(unittest.TestCase):
    def test_bands_causal(self):
        v=[float(i%100) for i in range(120)]
        self.assertEqual(adaptive_bands(v)[:80],adaptive_bands(v[:80]))
        self.assertEqual(adaptive_exhaustion(v)[:80],adaptive_exhaustion(v[:80]))
    def test_warmup(self):
        self.assertEqual(adaptive_bands([50]*20),[None]*20)
    def test_confluence_prefix(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%17,103+i%17,99+i%17,102+i%17) for i in range(150)]
        a=confluence(rows)
        self.assertEqual(a[:100],confluence(rows[:100]))
        self.assertTrue(any(x is not None for x in a))
        for x in a:
            if x is not None:
                self.assertLessEqual(abs(x["directional_score"]),1)
                self.assertIsNone(x["confidence"])

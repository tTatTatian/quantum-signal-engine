import unittest
from signal_batch import batch
class BatchTests(unittest.TestCase):
    def test_unavailable(self):
        def fetch(m,f):
            if m=="EUR/USD":raise RuntimeError("provider")
            return [],"UNAVAILABLE"
        rows=batch(fetch=fetch)
        self.assertEqual(len(rows),27)
        self.assertEqual(len({(r["market"],r["timeframe"]) for r in rows}),27)
        self.assertTrue(all(r["signal"]=="WAIT" and not r["operational_authorized"] for r in rows))
        self.assertEqual(sum(r["reason"]=="SCOPE_PROCESSING_FAILED" for r in rows),9)

import unittest
from datetime import datetime,timezone
from evidence_optimization import optimize
class OptimizationTests(unittest.TestCase):
    def test_empty(self):
        r=optimize("ETH/BTC","MN",[],[],datetime.now(timezone.utc))
        self.assertIsNone(r["research_score"])
        self.assertEqual(r["signal"],"WAIT")
        self.assertFalse(r["promotion_allowed"])

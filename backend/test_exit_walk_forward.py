import unittest
from datetime import datetime,timezone
from exit_walk_forward import optimize
class ExitWalkForwardTests(unittest.TestCase):
    def test_empty(self):
        r=optimize("ETH/BTC","MN","SELL","EXTREME_PIVOT",[],datetime.now(timezone.utc))
        self.assertEqual(r["folds"],[])
        self.assertEqual(r["paired_samples"],0)
        self.assertFalse(r["promotion_allowed"])

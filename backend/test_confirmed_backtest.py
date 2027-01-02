import unittest
from datetime import datetime,timezone
from confirmed_backtest import replay
class ConfirmedTests(unittest.TestCase):
    def test_empty(self):
        r=replay("ETH/USD","MN",[],datetime.now(timezone.utc))
        self.assertEqual(r["outcomes"],[])
        self.assertFalse(r["promotion_allowed"])

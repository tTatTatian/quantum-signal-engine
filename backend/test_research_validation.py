import unittest
from datetime import datetime,timezone
from research_validation import validate
class ValidationTests(unittest.TestCase):
    def test_empty(self):
        r=validate(dict(market="ETH/USD",timeframe="MN",side="BUY",entry_strategy="PIVOT",folds=[]),[],datetime.now(timezone.utc))
        self.assertEqual(r["stability"]["status"],"UNAVAILABLE")
        self.assertEqual(r["stress"]["0.0"]["status"],"UNAVAILABLE")
        self.assertFalse(r["promotion_allowed"])

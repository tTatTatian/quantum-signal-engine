import unittest
from datetime import datetime,timezone
from unified_research import run
class UnifiedResearchTests(unittest.TestCase):
    def test_empty(self):
        r=run("ETH/USD","MN",[],datetime.now(timezone.utc))
        self.assertEqual(r["paired_records"],0)
        self.assertEqual(r["reports"],[])
        self.assertFalse(r["promotion_allowed"])

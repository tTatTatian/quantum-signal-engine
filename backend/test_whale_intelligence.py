import unittest
from datetime import datetime,timezone
from whale_intelligence import observe
class WhaleTests(unittest.TestCase):
    def test_empty(self):
        r=observe([],{},[],datetime.now(timezone.utc))
        self.assertEqual(r["events"],[])
        self.assertFalse(r["coverage_verified"])
        self.assertEqual(r["signal"],"WAIT")

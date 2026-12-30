import unittest
from unittest.mock import patch
from external_feeds import calendar_snapshot,liquidity_change,external_gate
class FeedTests(unittest.TestCase):
    def test_missing_key(self):
        with patch.dict("os.environ",{},clear=True):
            self.assertEqual(calendar_snapshot()["status"],"NOT_CONFIGURED")
    def test_liquidity(self):
        x=liquidity_change(100,40)
        self.assertAlmostEqual(x["fractional_change"],-.6)
        self.assertIsNone(x["intent"])
    def test_gate(self):
        self.assertEqual(external_gate({"calendar":"FRESH_VERIFIED"})["status"],"WAIT")
        self.assertEqual(external_gate(dict.fromkeys(("calendar","news","liquidity"),"FRESH_VERIFIED"))["status"],"READY_FOR_RESEARCH")

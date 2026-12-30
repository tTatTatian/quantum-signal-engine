import unittest
from combined_intelligence import combine
class CombinedTests(unittest.TestCase):
    def test_conflict(self):
        self.assertEqual(combine({"a":1,"b":-1},{"a":.8,"b":.2})["scenario"],"WAIT")
    def test_missing(self):
        self.assertEqual(combine({"a":1,"b":None},{"a":.5,"b":.5})["scenario"],"WAIT")
    def test_agreement(self):
        x=combine({"a":1,"b":.8},{"a":.5,"b":.5})
        self.assertEqual(x["scenario"],"BULLISH")
        self.assertEqual(x["signal"],"WAIT")
        self.assertIsNone(x["confidence"])

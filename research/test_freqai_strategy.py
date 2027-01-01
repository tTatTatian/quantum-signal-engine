import unittest
from pandas import DataFrame
from strategies.QSEFreqAI import QSEFreqAI
class StrategyTests(unittest.TestCase):
    def test_features(self):
        s=QSEFreqAI({})
        c=DataFrame({"close":[100+i%7 for i in range(100)],"high":[102+i%7 for i in range(100)],"low":[98+i%7 for i in range(100)]})
        a=s.feature_engineering_expand_all(c.copy(),14,{})
        b=s.feature_engineering_expand_all(c.iloc[:80].copy(),14,{})
        self.assertTrue(a.iloc[:80].equals(b))
        self.assertEqual(s.populate_entry_trend(c.copy(),{})["enter_long"].sum(),0)
        self.assertEqual(s.populate_entry_trend(c.copy(),{})["enter_short"].sum(),0)

import unittest
from orderbook_intelligence import book_metrics,derivatives_context
class BookTests(unittest.TestCase):
    def test_depth(self):
        r=book_metrics([(99,2)],[(101,1)],200)
        self.assertAlmostEqual(r["spread_bps"],200)
        self.assertAlmostEqual(r["imbalance"],97/299)
        self.assertFalse(r["coverage_verified"])
    def test_crossed(self):
        self.assertEqual(book_metrics([(101,1)],[(100,1)])["status"],"UNAVAILABLE")
    def test_derivatives(self):
        r=derivatives_context(100,120,100,105,.001)
        self.assertTrue(r["long_crowding_candidate"])
        self.assertFalse(r["liquidations_verified"])
        self.assertIsNone(r["direction"])

import unittest
from datetime import datetime,timezone
from live_orderbook import parse_depth,fetch_depth
class DepthTests(unittest.TestCase):
    def test_parse(self):
        r=parse_depth({"error":[],"result":{"XETHZUSD":{"bids":[["99.9","2",1]],"asks":[["100.1","1",1]]}}},"ETH/USD",datetime.now(timezone.utc))
        self.assertEqual(r["status"],"OBSERVED")
        self.assertEqual(r["scope"],"SINGLE_VENUE")
        self.assertGreater(r["metrics"]["imbalance"],0)
    def test_provider_error(self):
        with self.assertRaises(ValueError):parse_depth({"error":["rate limit"]},"ETH/BTC",datetime.now(timezone.utc))
    def test_forex(self):
        self.assertEqual(fetch_depth("EUR/USD")["status"],"NOT_SUPPORTED")

import unittest
from datetime import datetime,timezone
from live_derivatives import parse_ticker,fetch_derivatives
class DerivativesTests(unittest.TestCase):
    def test_ticker(self):
        r=parse_ticker({"result":"success","tickers":[{"symbol":"PF_ETHUSD","openInterest":100,"fundingRate":.001,"markPrice":2000}]},datetime.now(timezone.utc))
        self.assertEqual(r["open_interest_raw"],100)
        self.assertFalse(r["units_verified"])
        self.assertIsNone(r["direction"])
    def test_scope(self):
        self.assertEqual(fetch_derivatives("ETH/BTC")["status"],"NOT_SUPPORTED")
        self.assertEqual(fetch_derivatives("EUR/USD")["status"],"NOT_SUPPORTED")
    def test_missing(self):
        with self.assertRaises(ValueError):parse_ticker({"result":"success","tickers":[]},datetime.now(timezone.utc))

import unittest
from freqai_adapter import research_scope,runtime
class AdapterTests(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(research_scope("EUR/USD","MN",[],[])["status"],"FOREX_ADAPTER")
        self.assertEqual(research_scope("ETH/USD","H1",["ETH/USDT"],["1h"])["status"],"UNAVAILABLE")
        self.assertEqual(research_scope("ETH/BTC","MN",["ETH/BTC"],["1M"])["status"],"UNAVAILABLE")
        x=research_scope("ETH/BTC","H1",["ETH/BTC"],["1h"])
        self.assertEqual(x["status"],"OFFLINE_RESEARCH_CANDIDATE")
        self.assertFalse(x["execution_enabled"])
        self.assertFalse(runtime()["freqai_verified"])

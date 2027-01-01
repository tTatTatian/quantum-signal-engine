import unittest,json,hashlib
from qse_freqai_dataset import export
class ExportTests(unittest.TestCase):
    def test_export(self):
        m={"scope":{"market":"ETH/BTC","timeframe":"MN","adapter":"FREQAI_RESEARCH","execution_enabled":False,"side":"SELL","strategy":"PIVOT","outcome":"TP1"},"features":["rsi","sell_pivot_strength"],"cutoff":"2026-06-01T00:00:00+00:00","rows":[{"origin":f"2026-0{i}-01T00:00:00+00:00","outcome_available_at":f"2026-0{i+1}-01T00:00:00+00:00","x":[30,2],"y":1} for i in (1,2,3)]}
        d={"manifest":m,"dataset_id":hashlib.sha256(json.dumps(m,sort_keys=True,allow_nan=False).encode()).hexdigest()}
        x=export(d,"2026-03-01T00:00:00+00:00")
        self.assertEqual((len(x["train"]),len(x["test"]),x["purged"]),(1,1,1))
        self.assertEqual(x["target_column"],"&-qse_sell_pivot_tp1")
        self.assertFalse(x["execution_enabled"])

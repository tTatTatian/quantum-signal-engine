import unittest
from datetime import datetime,timezone,timedelta
from opportunity_statistics import summarize
class StatsTests(unittest.TestCase):
    def test_frequencies(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r={"market":"ETH/USD","timeframe":"MN","side":"BUY","strategy":"PIVOT","outcome_available_at":t,"complete":True,"filled":True,"net_r":1,"mae_r":.5,"mfe_r":2,"bars_to_entry":1,"bars_to_exit":3,"targets_hit":[1,2],"stopped":False}
        rows=[{**r,"id":i} for i in range(30)]+[{**r,"id":30,"filled":False},{**r,"id":31,"outcome_available_at":t+timedelta(days=1)}]
        x=summarize(rows,"ETH/USD","MN","BUY","PIVOT",t)
        self.assertEqual(x["opportunities"],31)
        self.assertEqual(x["entry_frequency"]["frequency"],30/31)
        self.assertEqual(x["target_frequencies"]["2"]["frequency"],1)
        self.assertEqual(x["mean_net_r"],1)
        self.assertIsNone(x["confidence"])

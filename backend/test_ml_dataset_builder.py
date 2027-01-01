import unittest
from datetime import datetime,timedelta,timezone
from ml_contract import model_scope
from ml_dataset_builder import build
class DatasetTests(unittest.TestCase):
    def test_join(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        scope=model_scope("ETH/USD","MN","BUY","PIVOT","ENTRY")
        s={"market":"ETH/USD","timeframe":"MN","origin":t,"features_available_at":t,"features":{"rsi":30}}
        l={"scope":scope,"origin":t,"outcome_available_at":t+timedelta(days=1),"outcome":1}
        x=build([s],[l],scope,["rsi"],t+timedelta(days=2))
        self.assertEqual(len(x["manifest"]["rows"]),1)
        self.assertEqual(x,build([s],[l],scope,["rsi"],t+timedelta(days=2)))
        self.assertEqual(build([s],[l],scope,["rsi"],t+timedelta(days=1))["manifest"]["rows"],[])
        self.assertFalse(x["training_authorized"])

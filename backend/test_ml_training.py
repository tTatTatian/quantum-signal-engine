import unittest,tempfile
from datetime import datetime,timedelta,timezone
from ml_contract import model_scope
from ml_dataset_builder import build
from ml_training import run
from ml_registry import load
class TrainingTests(unittest.TestCase):
    def test_pipeline(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        s=model_scope("ETH/USD","M1","BUY","PIVOT","ENTRY")
        snaps=[];labels=[]
        for i in range(80):
            o=t+timedelta(days=i)
            snaps.append({"market":"ETH/USD","timeframe":"M1","origin":o,"features_available_at":o,"features":{"rsi":float(i%2)}})
            labels.append({"scope":s,"origin":o,"outcome_available_at":o+timedelta(hours=1),"outcome":i%2})
        d=build(snaps,labels,s,["rsi"],t+timedelta(days=81))
        with tempfile.TemporaryDirectory() as root:
            x=run(d,root,t+timedelta(days=60))
            self.assertTrue(x["beats_constant_baseline"])
            self.assertEqual(load(root,x["model_id"],s)["dataset_id"],d["dataset_id"])
            self.assertFalse(x["promotion_allowed"])

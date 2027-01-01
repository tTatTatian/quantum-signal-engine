import unittest
from datetime import datetime,timedelta,timezone
from ml_contract import model_scope,dataset
class MLTests(unittest.TestCase):
    def test_contract(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        s=model_scope("EUR/USD","MN","BUY","PIVOT","ENTRY")
        self.assertEqual(s["adapter"],"FOREX_RESEARCH")
        self.assertFalse(s["execution_enabled"])
        r={"scope":s,"origin":t,"features_available_at":t,"outcome_available_at":t+timedelta(days=1),"features":{"rsi":40},"outcome":1}
        self.assertEqual(len(dataset([r],s,["rsi"],t+timedelta(days=2))),1)
        self.assertEqual(dataset([r],s,["rsi"],t+timedelta(days=1)),[])
        with self.assertRaises(ValueError):dataset([{**r,"features_available_at":t+timedelta(seconds=1)}],s,["rsi"],t+timedelta(days=2))

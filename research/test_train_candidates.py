import unittest,hashlib,json
from datetime import datetime,timedelta,timezone
from train_candidates import compare
class CandidateTests(unittest.TestCase):
    def test_compare(self):
        t=datetime(2025,1,1,tzinfo=timezone.utc)
        m={"scope":{"market":"ETH/USD","timeframe":"D1","side":"BUY","strategy":"PIVOT","outcome":"ENTRY","adapter":"FREQAI_RESEARCH","execution_enabled":False},"features":["rsi"],"cutoff":(t+timedelta(days=150)).isoformat(),"rows":[{"origin":(t+timedelta(days=i)).isoformat(),"outcome_available_at":(t+timedelta(days=i,hours=1)).isoformat(),"x":[float(i%2)],"y":i%2} for i in range(140)]}
        d={"manifest":m,"dataset_id":hashlib.sha256(json.dumps(m,sort_keys=True,allow_nan=False).encode()).hexdigest()}
        r=compare(d,t+timedelta(days=110))
        self.assertEqual(set(r["scores"]),{"logistic","lightgbm","xgboost"})
        self.assertFalse(r["promotion_allowed"])

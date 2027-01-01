import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from ml_external_features import extract
class ExternalFeatureTests(unittest.TestCase):
    def test_scope(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        c=[Candle(t-timedelta(minutes=1),t,100,101,99,100)]
        r={"market":"ETH/USD","timeframe":"M1","group":"news","observed_at":t,"expires_at":t+timedelta(minutes=1),"verified":True,"score":.5}
        f=extract("ETH/USD","M1",c,[r,{**r,"group":"flows","observed_at":t+timedelta(seconds=1)}],t)["features"]
        self.assertEqual(f["external_news_score"],.5)
        self.assertIsNone(f["external_flows_score"])
        self.assertIsNone(extract("ETH/USD","M1",c,[r],t+timedelta(minutes=1))["features"]["external_news_score"])

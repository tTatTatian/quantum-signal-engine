import unittest
from datetime import datetime,timedelta,timezone
from unified_external import assess
class ExternalTests(unittest.TestCase):
    def test_scope_and_risk(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r={"market":"ETH/USD","timeframe":"H1","group":"news","observed_at":t,"expires_at":t+timedelta(hours=1),"verified":True,"score":.8,"high_risk":True}
        rows=[r,{**r,"group":"macro","score":-.8},{**r,"market":"ETH/BTC","group":"flows"}]
        x=assess("ETH/USD","H1",rows,t)
        self.assertEqual(x["coverage"],.25)
        self.assertTrue(x["contradiction"])
        self.assertEqual(x["signal"],"WAIT")
        self.assertEqual(x["groups"]["flows"]["status"],"MISSING")
        self.assertEqual(assess("ETH/USD","H1",rows,t+timedelta(hours=1))["coverage"],0)
    def test_future(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r={"market":"EUR/USD","timeframe":"MN","group":"calendar","observed_at":t+timedelta(days=1),"expires_at":t+timedelta(days=2),"verified":True}
        self.assertEqual(assess("EUR/USD","MN",[r],t)["coverage"],0)

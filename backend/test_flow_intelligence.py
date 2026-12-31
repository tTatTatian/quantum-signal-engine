import unittest
from datetime import datetime,timedelta,timezone
from flow_intelligence import Flow,anomaly,depth_change
class FlowTests(unittest.TestCase):
    def test_anomaly(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        def f(i,v):return Flow("venue",str(i),"ETH","netflow","ETH",t+timedelta(minutes=i),t+timedelta(minutes=i),v)
        rows=[f(i,i%3) for i in range(20)]
        result=anomaly(f(20,100),rows,t+timedelta(minutes=20))
        self.assertTrue(result["unusual"])
        self.assertIsNone(result["intent"])
        self.assertEqual(anomaly(f(20,100),rows,t)["status"],"UNAVAILABLE")
    def test_depth(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        a=Flow("venue","1","ETH","depth_1pct","USD",t,t,100)
        b=Flow("venue","2","ETH","depth_1pct","USD",t+timedelta(seconds=1),t+timedelta(seconds=1),40)
        self.assertTrue(depth_change(a,b)["depth_reduction_candidate"])
        self.assertIsNone(depth_change(a,b)["cause"])

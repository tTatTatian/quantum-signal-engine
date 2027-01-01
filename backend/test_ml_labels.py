import unittest
from datetime import datetime,timedelta,timezone
from ml_labels import labels
class LabelTests(unittest.TestCase):
    def test_labels(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc);end=t+timedelta(days=1)
        r={"complete":True,"filled":False,"outcome_available_at":end}
        def run(r,cut=end):return labels("ETH/USD","MN","SELL","PIVOT",t,r,cut)
        self.assertEqual([x["outcome"] for x in run(r)],[0])
        self.assertEqual(run(r,t),[])
        x=run({**r,"filled":True,"targets_hit":[1],"stopped":True,"net_r":-1,"mae_r":1,"mfe_r":2,"bars_to_entry":1,"bars_to_exit":2})
        self.assertEqual({v["scope"]["outcome"]:v["outcome"] for v in x},{"ENTRY":1,"TP1":1,"TP2":0,"TP3":0,"STOP":1})

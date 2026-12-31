import unittest
from datetime import datetime,timedelta,timezone
from dataclasses import replace
from onchain_flows import Transfer,summarize_transfers
class TransferTests(unittest.TestCase):
    def test_flow(self):
        now=datetime(2026,1,1,tzinfo=timezone.utc)
        a,b="0x"+"1"*40,"0x"+"2"*40
        t=Transfer(1,"0x"+"a"*64,0,"ETH",a,b,10**18,18,now,now,True)
        labels={b:{"verified":True,"kind":"EXCHANGE","known_at":now}}
        def run(rows):return summarize_transfers(rows,1,"ETH",labels,now,now-timedelta(hours=1))
        self.assertEqual(run([t,t])["count"],1)
        self.assertEqual(float(run([t])["totals"]["exchange_inflow"]),1)
        self.assertEqual(run([replace(t,finalized=False)])["count"],0)
        labels[b]["known_at"]=now+timedelta(seconds=1)
        self.assertEqual(float(run([t])["totals"]["unclassified"]),1)

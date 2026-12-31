import unittest
from datetime import datetime,timezone,timedelta
from decimal import Decimal
from dataclasses import replace
from stablecoin_intelligence import Supply,supply_change,peg_evidence
class StablecoinTests(unittest.TestCase):
    def test_supply(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        a=Supply("USDC",1,"contract",1,Decimal(100),t,True)
        b=replace(a,block=2,amount=Decimal(120),observed_at=t+timedelta(seconds=1))
        self.assertEqual(supply_change(a,b,b.observed_at)["delta_tokens"],"20")
        self.assertEqual(supply_change(a,b,t)["status"],"UNAVAILABLE")
        with self.assertRaises(ValueError):supply_change(a,replace(b,chain_id=8453),b.observed_at)
    def test_peg(self):
        self.assertEqual(Decimal(peg_evidence("EURC","EUR",Decimal(".99"))["deviation_bps"]),Decimal(-100))
        with self.assertRaises(ValueError):peg_evidence("EURC","USD",Decimal(1))

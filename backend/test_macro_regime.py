import unittest
from datetime import datetime,timedelta,timezone
from macro_regime import regime,GROUPS
class RegimeTests(unittest.TestCase):
    def test_coverage_conflict(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        item={"score":.8,"observed_at":t,"expires_at":t+timedelta(days=1),"verified":True}
        rows={g:dict(item) for g in GROUPS}
        self.assertEqual(regime(rows,"MN",t)["regime"],"RISK_ON_CANDIDATE")
        rows["policy"]["score"]=-.8
        self.assertTrue(regime(rows,"MN",t)["contradiction"])
        self.assertEqual(regime(rows,"MN",t)["regime"],"UNKNOWN")
        self.assertEqual(regime(rows,"M1",t+timedelta(days=1))["coverage"],0)
        self.assertEqual(regime({"risk":item},"D1",t)["regime"],"UNKNOWN")

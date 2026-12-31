import unittest
from datetime import datetime,timedelta,timezone
from adaptive_exit import assess_exit
class AdaptiveExitTests(unittest.TestCase):
    def test_exit(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        e={"observed_at":t,"expires_at":t+timedelta(hours=1),"verified":True,"score":-.8}
        self.assertEqual(assess_exit("BUY",{"structure":e,"pivot":e},t)["action"],"REVIEW_PROTECTION")
        self.assertEqual(assess_exit("BUY",{"structure":e,"momentum":e},t)["action"],"EXIT_CANDIDATE")
        self.assertEqual(assess_exit("SELL",{"structure":e,"momentum":e},t)["action"],"INSUFFICIENT_EVIDENCE")
        self.assertEqual(assess_exit("BUY",{"structure":e,"momentum":e},t-timedelta(seconds=1))["coverage"],0)

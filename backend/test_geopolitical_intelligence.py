import unittest
from datetime import datetime,timezone,timedelta
from geopolitical_intelligence import assess
class GeopoliticalTests(unittest.TestCase):
    def test_group(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        row={"headline":"New sanctions announced","source":"A","published_at":t.isoformat(),"observed_at":t.isoformat()}
        r=assess([row,{**row,"source":"B"},{**row,"headline":"Military conflict","observed_at":(t+timedelta(days=1)).isoformat()}],{},t)
        self.assertEqual(len(r["events"]),1)
        self.assertEqual(r["events"][0]["sources"],["A","B"])
        self.assertFalse(r["events"][0]["independent_corroboration_verified"])
        self.assertEqual(r["signal"],"WAIT")

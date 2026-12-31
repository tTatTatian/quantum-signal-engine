import unittest
from datetime import datetime,timezone
from macro_surprises import difference,release_evidence
class SurpriseTests(unittest.TestCase):
    def test_units(self):
        self.assertAlmostEqual(difference("3.2%","3%"),.2)
        self.assertEqual(difference("250K","0.2M"),50000)
        self.assertIsNone(difference("3%","3"))
        self.assertIsNone(difference("N/A","3"))
    def test_causality(self):
        t=datetime(2026,1,1,12,tzinfo=timezone.utc)
        r={"source":"test","observed_at":"2026-01-01T11:00:00Z","payload":{"CalendarId":"1","Date":"2026-01-01T13:00:00Z","Actual":"3%","Forecast":"2%"}}
        self.assertIsNone(release_evidence(r,t)["surprise"])
        r["observed_at"]="2026-01-01T14:00:00Z"
        self.assertIsNone(release_evidence(r,t))

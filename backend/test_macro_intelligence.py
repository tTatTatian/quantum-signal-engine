import unittest
from datetime import datetime,timezone
from macro_intelligence import normalize,macro_context,numeric
class MacroTests(unittest.TestCase):
    def test_numeric(self):
        self.assertIsNone(numeric("2%"))
        self.assertIsNone(numeric("nan"))
        self.assertEqual(numeric("2"),2)
    def test_context(self):
        t=datetime(2026,1,1,12,tzinfo=timezone.utc)
        s={"status":"OBSERVED","events":[{"source":"Trading Economics","observed_at":t.isoformat(),"payload":{"CalendarId":"1","Country":"United States","Date":"2026-01-01T12:05:00Z","Importance":3,"Actual":"2","Forecast":"1"}}]}
        self.assertEqual(len(normalize(s)),1)
        result=macro_context(s,"ETH/BTC","M1",t)
        self.assertTrue(result["high_event_risk"])
        self.assertFalse(result["events"][0]["released"])
        self.assertIsNone(result["events"][0]["standardized_surprise"])
        self.assertEqual(result["signal"],"WAIT")
    def test_missing(self):
        self.assertEqual(macro_context({},"EUR/USD","MN",datetime.now(timezone.utc))["status"],"UNAVAILABLE")

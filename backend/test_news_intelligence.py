import unittest
from datetime import datetime,timezone
from news_intelligence import snapshot,classify
class NewsTests(unittest.TestCase):
    def test_classification(self):
        self.assertIn("GEOPOLITICS",classify("Ceasefire talks resume"))
        self.assertNotIn("REGULATION",classify("Second quarter results"))
    def test_snapshot(self):
        now=datetime(2026,1,1,12,tzinfo=timezone.utc)
        r={"headline":"ECB rate cut","source":"test","published_at":"2026-01-01T10:00:00Z","observed_at":"2026-01-01T11:00:00Z"}
        future={**r,"headline":"Future news","observed_at":"2026-01-01T13:00:00Z"}
        result=snapshot([r,{**r,"source":"other"},future],now)
        self.assertEqual(len(result["events"]),1)
        self.assertEqual(len(result["events"][0]["sources"]),2)
        self.assertIsNone(result["events"][0]["direction"])

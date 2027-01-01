import unittest,tempfile,json
from pathlib import Path
from event_ingestion import ingest
class IngestionTests(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.json"
            def news(s):return {"status":"OBSERVED","records":[{"url":"https://example.com/a","headline":"Example","published_at":"2026-01-01T00:00:00+00:00","observed_at":"2026-01-01T00:01:00+00:00"}]}
            cal=lambda:{"status":"NOT_CONFIGURED","events":[]}
            self.assertEqual(ingest(p,news,cal)["written"],2)
            self.assertEqual(len(json.loads(p.read_text())),2)
            self.assertEqual(ingest(p,lambda s:{"status":"UNAVAILABLE"},cal)["written"],0)
            self.assertTrue(p.exists())

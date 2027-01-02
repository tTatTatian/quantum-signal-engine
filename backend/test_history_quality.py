import unittest,tempfile
from pathlib import Path
from datetime import datetime,timezone
from store import CandleStore
from history_quality import audit
class QualityTests(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"history.db";CandleStore(p).close()
            r=audit(p,datetime.now(timezone.utc))
            self.assertEqual(len(r["reports"]),27)
            self.assertTrue(all(x["status"]=="EMPTY" for x in r["reports"]))
            self.assertFalse(r["training_authorized"])

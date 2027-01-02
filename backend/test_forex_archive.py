import unittest,tempfile
from pathlib import Path
from datetime import datetime,timezone
from forex_archive import load
class ForexArchiveTests(unittest.TestCase):
    def test_weekend(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fx.csv"
            p.write_text("start,open,high,low,close\n2026-01-02T21:00:00+00:00,1,1.1,.9,1\n2026-01-04T22:00:00+00:00,1,1.1,.9,1\n")
            r=load(p,"fixture","H1",datetime(2026,1,5,tzinfo=timezone.utc))
            self.assertEqual(len(r["regular_weekend_gaps"]),1)
            self.assertEqual(r["unresolved_gaps"],[])
            self.assertFalse(r["manifest"]["training_authorized"])

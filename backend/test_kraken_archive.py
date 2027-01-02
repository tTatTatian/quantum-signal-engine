import unittest,tempfile,zipfile
from pathlib import Path
from datetime import datetime,timezone
from kraken_archive import load
class ArchiveTests(unittest.TestCase):
    def test_archive(self):
        t=datetime(2024,1,1,tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr("ETHUSD_1.csv",f"{int(t.timestamp())},10,12,9,11,5,3\n")
            r=load(p,"ETH/USD","M1",datetime(2024,1,2,tzinfo=timezone.utc))
            self.assertEqual(len(r["candles"]),1)
            self.assertEqual(r["candles"][0].volume,5)
            self.assertFalse(r["training_authorized"])

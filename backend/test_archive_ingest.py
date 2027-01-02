import tempfile,unittest,zipfile
from pathlib import Path
from datetime import datetime,timezone
from archive_ingest import ingest
from store import CandleStore
class ArchiveIngestTest(unittest.TestCase):
    def test_scoped_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);archive=root/"a.zip";db=root/"a.db"
            with zipfile.ZipFile(archive,"w") as z:z.writestr("ETHUSD_1.csv","1704067200,100,102,99,101,5,2\n")
            result=ingest(archive,db,datetime(2024,1,2,tzinfo=timezone.utc))
            self.assertFalse(result["training_authorized"])
            self.assertEqual(len(result["reports"]),18)
            store=CandleStore(db)
            try:self.assertEqual(len(store.get("KRAKEN_ARCHIVE_UNVERIFIED","ETH/USD","M1")),1)
            finally:store.close()

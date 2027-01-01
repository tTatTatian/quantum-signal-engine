import unittest,tempfile,os
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
class ResearchAPITests(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{"QSE_STATE_PATH":d+"/absent.db"}):
            c=TestClient(app)
            self.assertEqual(len(c.get("/research").json()),27)
            self.assertEqual(len(c.get("/research?market=ETH/BTC&timeframe=MN").json()),1)
            self.assertEqual(c.get("/research?timeframe=30d").status_code,400)
            self.assertTrue(all(r["signal"]=="WAIT" for r in c.get("/research").json()))

import unittest
from datetime import datetime,timedelta,timezone
from global_macro import Observation,series_context,cross_asset
from candles import Candle
class MacroTests(unittest.TestCase):
    def test_revision(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        a=Observation("CPI","fixture","percent",t,t,3)
        b=Observation("CPI","fixture","percent",t,t+timedelta(days=1),4)
        self.assertEqual(series_context([a,b],t)["series"][0]["value"],3)
    def test_correlation(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i,102+i,99+i,101+i) for i in range(25)]
        self.assertAlmostEqual(cross_asset(rows,rows,t+timedelta(minutes=25))["correlation"],1)
        self.assertEqual(cross_asset(rows,rows,t)["status"],"UNAVAILABLE")

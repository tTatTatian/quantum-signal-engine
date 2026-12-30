import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from pivot_forecast import forecast
class ForecastTests(unittest.TestCase):
    def test_history(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),100+i%17,103+i%17,99+i%17,102+i%17) for i in range(500)]
        self.assertEqual(forecast(rows[:30])["status"],"UNAVAILABLE")
        x=forecast(rows)
        self.assertEqual(x["status"],"RESEARCH_ONLY")
        self.assertIsNone(x["confidence"])
        self.assertEqual(x["low_quantiles"],sorted(x["low_quantiles"]))
        self.assertEqual(x["high_quantiles"],sorted(x["high_quantiles"]))
        self.assertTrue(1<=x["low_timing_median"]<=10)
        self.assertLessEqual(x["samples"],40)

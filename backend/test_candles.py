import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle,bounds,aggregate
class CandleTests(unittest.TestCase):
    def setUp(self):
        self.t=datetime(2026,12,28,tzinfo=timezone.utc)
        self.rows=[Candle(self.t+timedelta(minutes=i),self.t+timedelta(minutes=i+1),10,12,9,11,2) for i in range(5)]
    def test_complete(self):
        c=aggregate(self.rows,"M5",self.t+timedelta(minutes=5))[0]
        self.assertEqual((c.open,c.high,c.low,c.close,c.volume),(10,12,9,11,10))
    def test_incomplete(self):
        self.assertEqual(aggregate(self.rows,"M5",self.t+timedelta(minutes=4)),[])
    def test_gap(self):
        self.assertEqual(aggregate(self.rows[:2]+self.rows[3:],"M5",self.t+timedelta(minutes=5)),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): aggregate(self.rows+self.rows[:1],"M5",self.t+timedelta(minutes=5))
    def test_calendar(self):
        self.assertEqual(bounds(self.t,"W1")[0],self.t)
        self.assertEqual(bounds(self.t,"MN1")[1],datetime(2027,1,1,tzinfo=timezone.utc))
if __name__=="__main__": unittest.main()

import unittest
from datetime import datetime,timedelta,timezone
from candles import Candle
from oscillators import adaptive_rsi,stochastic_engine,stoch_rsi_engine,divergence,crossovers,exhaustion
class OscillatorTests(unittest.TestCase):
    def test_cross(self):
        self.assertEqual(crossovers([None,1,3,1],[None,2,2,2]),[0,0,1,-1])
    def test_exhaustion(self):
        self.assertEqual(exhaustion([None,20,35,80,65]),[0,0,1,0,-1])
    def test_prefix(self):
        x=[100+i%11 for i in range(100)]
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),v,v+1,v-1,v) for i,v in enumerate(x)]
        self.assertEqual(adaptive_rsi(x)[:60],adaptive_rsi(x[:60]))
        for f,arg in ((stochastic_engine,rows),(stoch_rsi_engine,x)):
            self.assertEqual(tuple(a[:60] for a in f(arg)),f(arg[:60]))
    def test_divergence_confirmation(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        x=[10,8,10,9,7,10,11]
        rows=[Candle(t+timedelta(minutes=i),t+timedelta(minutes=i+1),v,v+1,v-1,v) for i,v in enumerate(x)]
        osc=[50,20,50,45,30,50,60]
        events=divergence(rows,osc,left=1,right=1,min_gap=1)
        self.assertTrue(any(e["signal"]=="REGULAR_BULLISH" and e["confirmed_index"]==5 for e in events))
        self.assertFalse(any(e["signal"]=="REGULAR_BULLISH" for e in divergence(rows[:5],osc[:5],left=1,right=1,min_gap=1)))

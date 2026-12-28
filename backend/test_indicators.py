import unittest
from indicators import sma,ema,rsi,stochastic,stoch_rsi,bollinger,macd
class IndicatorTests(unittest.TestCase):
    def test_sma(self): self.assertEqual(sma([1,2,3,4],3),[None,None,2,3])
    def test_ema(self): self.assertEqual(ema([1,2,3,4],3),[None,None,2,3])
    def test_rsi(self):
        self.assertEqual(rsi(list(range(1,20)))[-1],100)
        self.assertEqual(rsi([5]*20)[-1],50)
        self.assertEqual(rsi(list(range(20,1,-1)))[-1],0)
    def test_stochastic(self): self.assertEqual(stochastic([3]*5,[1]*5,[2]*5,3),[None,None,50,50,50])
    def test_stoch_rsi(self): self.assertEqual(stoch_rsi([5]*40)[-1],50)
    def test_bollinger(self): self.assertEqual(bollinger([5]*20)[-1],(5,5,5))
    def test_macd(self): self.assertEqual(macd([5]*50)[2][-1],0)
    def test_prefix_invariance(self):
        x=[100+i%7 for i in range(80)]
        for f in (sma,ema,rsi,stoch_rsi,bollinger,macd):
            if f in (sma,ema): self.assertEqual(f(x,14)[:50],f(x[:50],14))
            elif f is macd:
                self.assertEqual(tuple(a[:50] for a in f(x)),f(x[:50]))
            else:self.assertEqual(f(x)[:50],f(x[:50]))

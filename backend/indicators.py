"""Causal indicators. None denotes insufficient history."""
from math import sqrt,isfinite

def validate(values,period):
    if not isinstance(period,int) or period<1: raise ValueError("Invalid period")
    if any(not isfinite(v) for v in values): raise ValueError("Nonfinite input")

def sma(values,period):
    validate(values,period)
    return [None if i+1<period else sum(values[i-period+1:i+1])/period for i in range(len(values))]

def smooth(values,period,alpha):
    validate(values,period)
    out=[None]*len(values)
    if len(values)<period: return out
    out[period-1]=sum(values[:period])/period
    for i in range(period,len(values)): out[i]=out[i-1]+alpha*(values[i]-out[i-1])
    return out

def ema(values,period): return smooth(values,period,2/(period+1))
def wilder(values,period): return smooth(values,period,1/period)

def rsi(values,period=14):
    validate(values,period)
    changes=[b-a for a,b in zip(values,values[1:])]
    gains=wilder([max(x,0) for x in changes],period)
    losses=wilder([max(-x,0) for x in changes],period)
    return ([None] if values else [])+[None if g is None else (50.0 if g==l==0 else 100.0 if l==0 else 100-100/(1+g/l)) for g,l in zip(gains,losses)]

def stochastic(high,low,close,period=14):
    validate(high,period);validate(low,period);validate(close,period)
    if not len(high)==len(low)==len(close): raise ValueError("Length mismatch")
    out=[]
    for i,c in enumerate(close):
        if i+1<period: out.append(None);continue
        h=max(high[i-period+1:i+1]);l=min(low[i-period+1:i+1])
        out.append(50.0 if h==l else 100*(c-l)/(h-l))
    return out

def stoch_rsi(values,rsi_period=14,period=14):
    validate(values,period)
    rs=rsi(values,rsi_period);out=[]
    for i,x in enumerate(rs):
        w=rs[max(0,i-period+1):i+1]
        if len(w)<period or any(v is None for v in w):out.append(None);continue
        lo=min(w);hi=max(w)
        out.append(50.0 if hi==lo else 100*(x-lo)/(hi-lo))
    return out

def atr(candles,period=14):
    tr=[max(c.high-c.low,abs(c.high-candles[i-1].close),abs(c.low-candles[i-1].close)) if i else c.high-c.low for i,c in enumerate(candles)]
    return wilder(tr,period)

def bollinger(values,period=20,multiplier=2):
    validate(values,period)
    mid=sma(values,period);out=[]
    for i,m in enumerate(mid):
        if m is None:out.append(None);continue
        sd=sqrt(sum((x-m)**2 for x in values[i-period+1:i+1])/period)
        out.append((m-multiplier*sd,m,m+multiplier*sd))
    return out

def macd(values,fast=12,slow=26,signal=9):
    if not 0<fast<slow:raise ValueError("Invalid MACD periods")
    a=ema(values,fast);b=ema(values,slow)
    line=[None if y is None else x-y for x,y in zip(a,b)]
    valid=[x for x in line if x is not None]
    sig=[None]*min(slow-1,len(values))+ema(valid,signal)
    hist=[None if y is None else x-y for x,y in zip(line,sig)]
    return line,sig,hist

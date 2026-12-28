"""Causal trend and volatility features."""
from math import sqrt
from indicators import validate,ema,wilder,atr

def wma(values,period):
    validate(values,period)
    den=period*(period+1)/2
    return [None if i+1<period else sum((j+1)*v for j,v in enumerate(values[i-period+1:i+1]))/den for i in range(len(values))]

def hma(values,period=20):
    validate(values,period)
    a=wma(values,max(1,period//2)); b=wma(values,period)
    raw=[2*x-y for x,y in zip(a,b) if y is not None]
    return [None]*min(period-1,len(values))+wma(raw,max(1,int(sqrt(period))))

def roc(values,period=12):
    validate(values,period)
    return [None if i<period or values[i-period]==0 else 100*(v/values[i-period]-1) for i,v in enumerate(values)]

def keltner(candles,period=20,multiplier=2):
    mid=ema([c.close for c in candles],period)
    ranges=atr(candles,period)
    return [None if m is None else (m-multiplier*a,m,m+multiplier*a) for m,a in zip(mid,ranges)]

def dmi(candles,period=14):
    plus=[];minus=[];tr=[]
    for a,b in zip(candles,candles[1:]):
        up=b.high-a.high; down=a.low-b.low
        plus.append(up if up>max(down,0) else 0)
        minus.append(down if down>max(up,0) else 0)
        tr.append(max(b.high-b.low,abs(b.high-a.close),abs(b.low-a.close)))
    p=wilder(plus,period);m=wilder(minus,period);t=wilder(tr,period)
    pos=[None if a is None else 100*a/b if b else 0 for a,b in zip(p,t)]
    neg=[None if a is None else 100*a/b if b else 0 for a,b in zip(m,t)]
    dx=[100*abs(a-b)/(a+b) if a+b else 0 for a,b in zip(pos,neg) if a is not None]
    pad=[None]*min(period,len(candles))
    return ([None]+pos if candles else [],[None]+neg if candles else [],pad+wilder(dx,period))

def supertrend(candles,period=10,multiplier=3):
    ranges=atr(candles,period);out=[];upper=lower=None;direction=0
    for i,(c,a) in enumerate(zip(candles,ranges)):
        if a is None:out.append(None);continue
        mid=(c.high+c.low)/2;u=mid+multiplier*a;l=mid-multiplier*a
        if upper is None:
            upper,lower=u,l;direction=1 if c.close>=mid else -1
        else:
            prev=candles[i-1].close
            upper=u if u<upper or prev>upper else upper
            lower=l if l>lower or prev<lower else lower
            if direction<0 and c.close>upper:direction=1
            elif direction>0 and c.close<lower:direction=-1
        out.append((direction,lower if direction>0 else upper))
    return out

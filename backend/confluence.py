"""Research-only causal evidence aggregation; scores are not probabilities."""
from math import isfinite
from indicators import rsi,ema
from oscillators import stochastic_engine,stoch_rsi_engine

def adaptive_bands(values,window=60,min_samples=20):
    if not 2<=min_samples<=window:raise ValueError("Invalid window")
    out=[]
    for i in range(len(values)):
        w=sorted(v for v in values[max(0,i-window):i] if v is not None and isfinite(v))
        if len(w)<min_samples:out.append(None);continue
        lo=max(10,min(40,w[int(.2*(len(w)-1))]))
        hi=min(90,max(60,w[int(.8*(len(w)-1))]))
        out.append((lo,hi))
    return out

def adaptive_exhaustion(values):
    bands=adaptive_bands(values);out=[0]*len(values)
    for i in range(1,len(values)):
        if bands[i] is None or values[i-1] is None or values[i] is None:continue
        lo,hi=bands[i];a,b=values[i-1:i+1]
        if a<=lo<b:out[i]=1
        elif a>=hi>b:out[i]=-1
    return out

def confluence(candles):
    close=[c.close for c in candles]
    fast=ema(close,20);slow=ema(close,50)
    r=rsi(close);k,d,_=stochastic_engine(candles)
    sk,sd,_=stoch_rsi_engine(close)
    ex=[adaptive_exhaustion(v) for v in (r,k,sk)]
    out=[]
    for i in range(len(close)):
        if any(v[i] is None for v in (fast,slow,r,k,d,sk,sd)):
            out.append(None);continue
        sign=lambda x:1 if x>0 else -1 if x<0 else 0
        trend=sign(fast[i]-slow[i])
        momentum=(sign(r[i]-50)+sign(k[i]-d[i])+sign(sk[i]-sd[i]))/3
        reversal=sum(v[i] for v in ex)/3
        out.append({"trend":trend,"momentum":momentum,"reversal":reversal,"directional_score":(trend+momentum)/2,"status":"RESEARCH_ONLY","confidence":None})
    return out

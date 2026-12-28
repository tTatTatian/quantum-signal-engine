"""Causal oscillator features; no future pivot information."""
from indicators import rsi, stochastic, stoch_rsi, sma
from market_structure import confirmed_pivots

def smooth_optional(values,period):
    if period<1: raise ValueError("Invalid period")
    out=[]
    for i in range(len(values)):
        w=values[max(0,i-period+1):i+1]
        out.append(sum(w)/period if len(w)==period and all(v is not None for v in w) else None)
    return out

def crossovers(a,b):
    if len(a)!=len(b): raise ValueError("Length mismatch")
    out=[0]*len(a)
    for i in range(1,len(a)):
        if any(v is None for v in (a[i-1],b[i-1],a[i],b[i])): continue
        if a[i-1]<=b[i-1] and a[i]>b[i]:out[i]=1
        elif a[i-1]>=b[i-1] and a[i]<b[i]:out[i]=-1
    return out

def stochastic_engine(candles,period=14,k_period=3,d_period=3):
    raw=stochastic([c.high for c in candles],[c.low for c in candles],[c.close for c in candles],period)
    k=smooth_optional(raw,k_period);d=smooth_optional(k,d_period)
    return k,d,crossovers(k,d)

def stoch_rsi_engine(values,rsi_period=14,period=14,k_period=3,d_period=3):
    raw=stoch_rsi(values,rsi_period,period)
    k=smooth_optional(raw,k_period);d=smooth_optional(k,d_period)
    return k,d,crossovers(k,d)

def adaptive_rsi(values,periods=(7,14,21),window=20):
    if window<2 or len(periods)!=3: raise ValueError("Invalid configuration")
    variants=[rsi(values,p) for p in periods]
    out=[]
    for i in range(len(values)):
        if i<window:out.append(None);continue
        w=values[i-window:i+1]
        travel=sum(abs(b-a) for a,b in zip(w,w[1:]))
        efficiency=abs(w[-1]-w[0])/travel if travel else 0
        j=0 if efficiency>=0.6 else 1 if efficiency>=0.3 else 2
        out.append(variants[j][i])
    return out

def divergence(candles,oscillator,left=3,right=3,min_gap=4,max_gap=60):
    if len(candles)!=len(oscillator):raise ValueError("Length mismatch")
    if not 1<=min_gap<=max_gap:raise ValueError("Invalid gap")
    previous={};out=[]
    for p in confirmed_pivots(candles,left,right):
        i=p["pivot_index"];v=oscillator[i];kind=p["kind"]
        if v is None:continue
        old=previous.get(kind)
        previous[kind]=(i,p["price"],v)
        if old is None or not min_gap<=i-old[0]<=max_gap:continue
        _,price,ov=old;np=p["price"];label=None
        if kind=="LOW":
            if np<price and v>ov:label="REGULAR_BULLISH"
            elif np>price and v<ov:label="HIDDEN_BULLISH"
        else:
            if np>price and v<ov:label="REGULAR_BEARISH"
            elif np<price and v>ov:label="HIDDEN_BEARISH"
        if label:out.append({**p,"signal":label,"previous_index":old[0]})
    return out

def exhaustion(values,lower=30,upper=70):
    if not 0<=lower<upper<=100:raise ValueError("Invalid thresholds")
    out=[0]*len(values)
    for i in range(1,len(values)):
        a,b=values[i-1:i+1]
        if a is None or b is None:continue
        if a<=lower<b:out[i]=1
        elif a>=upper>b:out[i]=-1
    return out

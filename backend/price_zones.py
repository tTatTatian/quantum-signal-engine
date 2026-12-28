"""Causal price-zone research features; no claim of institutional order visibility."""
from indicators import atr
from market_structure import confirmed_pivots

def classical_pivots(candles):
    out=[]
    for i in range(len(candles)):
        if i==0:out.append(None);continue
        c=candles[i-1];p=(c.high+c.low+c.close)/3;d=c.high-c.low
        out.append({"P":p,"R1":2*p-c.low,"S1":2*p-c.high,"R2":p+d,"S2":p-d,"R3":c.high+2*(p-c.low),"S3":c.low-2*(c.high-p)})
    return out

def fair_value_gaps(candles):
    out=[]
    for i in range(2,len(candles)):
        a,b,c=candles[i-2:i+1]
        if c.low>a.high:out.append({"index":i,"side":"BULLISH","low":a.high,"high":c.low})
        elif c.high<a.low:out.append({"index":i,"side":"BEARISH","low":c.high,"high":a.low})
    return out

def supply_demand(candles,left=3,right=3):
    ranges=atr(candles);out=[]
    for p in confirmed_pivots(candles,left,right):
        a=ranges[p["pivot_index"]]
        if a is None or a<=0:continue
        v=p["price"];d=p["kind"]=="LOW"
        out.append({"confirmed_index":p["confirmed_index"],"kind":"DEMAND" if d else "SUPPLY","low":v if d else max(0,v-a*.5),"high":v+a*.5 if d else v})
    return out

def order_block_proxy(candles,lookback=5,multiplier=1.5):
    if lookback<1 or multiplier<=0:raise ValueError("Invalid settings")
    ranges=atr(candles);out=[]
    for i,c in enumerate(candles):
        if i==0 or ranges[i-1] is None:continue
        body=c.close-c.open
        if abs(body)<multiplier*ranges[i-1]:continue
        for j in range(i-1,max(-1,i-lookback-1),-1):
            b=candles[j]
            if (body>0 and b.close<b.open) or (body<0 and b.close>b.open):
                out.append({"confirmed_index":i,"source_index":j,"side":"BULLISH" if body>0 else "BEARISH","low":b.low,"high":b.high})
                break
    return out

def anchored_vwap(candles,anchor=0,volume_kind="unknown"):
    if anchor<0:raise ValueError("Invalid anchor")
    out=[None]*len(candles)
    if volume_kind!="traded":return out
    pv=vol=0
    for i in range(anchor,len(candles)):
        c=candles[i]
        if c.volume is None:return out[:i]+[None]*(len(candles)-i)
        pv+=(c.high+c.low+c.close)/3*c.volume;vol+=c.volume
        if vol>0:out[i]=pv/vol
    return out

def volume_profile_proxy(candles,bins=24,volume_kind="unknown"):
    if not 2<=bins<=200:raise ValueError("Invalid bins")
    if not candles or volume_kind!="traded" or any(c.volume is None for c in candles):return None
    lo=min(c.low for c in candles);hi=max(c.high for c in candles)
    if hi<=lo:return None
    step=(hi-lo)/bins;v=[0.0]*bins
    for c in candles:
        p=(c.high+c.low+c.close)/3
        v[min(bins-1,max(0,int((p-lo)/step)))]+=c.volume
    if sum(v)<=0:return None
    poc=max(range(bins),key=lambda i:v[i]);a=b=poc;total=v[poc]
    while total<.7*sum(v) and (a>0 or b<bins-1):
        if a>0 and (b==bins-1 or v[a-1]>=v[b+1]):a-=1;total+=v[a]
        else:b+=1;total+=v[b]
    return {"poc":lo+(poc+.5)*step,"val":lo+a*step,"vah":lo+(b+1)*step,"method":"CANDLE_TYPICAL_PRICE_PROXY"}

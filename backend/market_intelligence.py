"""Causal market context; thresholds are research defaults."""
from indicators import atr,bollinger
from advanced_indicators import dmi,keltner
from market_structure import confirmed_pivots

def regime(candles):
    _,_,adx=dmi(candles)
    ranges=atr(candles)
    bb=bollinger([c.close for c in candles])
    kc=keltner(candles)
    out=[]
    for i,c in enumerate(candles):
        a=adx[i]
        if a is None or bb[i] is None or kc[i] is None:
            out.append(None);continue
        compression=bb[i][0]>kc[i][0] and bb[i][2]<kc[i][2]
        history=[ranges[j]/candles[j].close for j in range(max(0,i-50),i) if ranges[j] is not None]
        ratio=ranges[i]/c.close
        baseline=sum(history)/len(history) if history else None
        out.append({"trend_regime":"TRENDING" if a>=25 else "RANGING" if a<=20 else "TRANSITION","compression":compression,"volatility_ratio":ratio/baseline if baseline else None})
    return out

def ichimoku(candles):
    def midpoint(i,n):
        if i+1<n:return None
        w=candles[i-n+1:i+1]
        return (max(c.high for c in w)+min(c.low for c in w))/2
    out=[]
    for i in range(len(candles)):
        t=midpoint(i,9);k=midpoint(i,26)
        out.append({"tenkan":t,"kijun":k,"span_a_unshifted":(t+k)/2 if k is not None else None,"span_b_unshifted":midpoint(i,52)})
    return out

def fibonacci(low,high):
    if not 0<low<high:raise ValueError("Invalid swing")
    d=high-low
    return {"buy_retracement":{str(r):high-d*r for r in (.236,.382,.5,.618,.786)},"sell_retracement":{str(r):low+d*r for r in (.236,.382,.5,.618,.786)},"up_extensions":{str(r):low+d*r for r in (1.272,1.618,2.618)},"down_extensions":{str(r):high-d*r for r in (1.272,1.618,2.618) if high-d*r>0}}

def liquidity_sweeps(candles,left=3,right=3):
    events={}
    for p in confirmed_pivots(candles,left,right):events.setdefault(p["confirmed_index"],[]).append(p)
    high=low=None;out=[]
    for i,c in enumerate(candles):
        bullish=low is not None and c.low<low and c.close>low
        bearish=high is not None and c.high>high and c.close<high
        out.append({"bullish":bullish,"bearish":bearish,"support":low,"resistance":high})
        if low is not None and c.low<low:low=None
        if high is not None and c.high>high:high=None
        for p in events.get(i,[]):
            if p["kind"]=="HIGH":high=p["price"]
            else:low=p["price"]
    return out

def cci(candles,period=20):
    if period<1:raise ValueError("Invalid period")
    x=[(c.high+c.low+c.close)/3 for c in candles];out=[]
    for i,v in enumerate(x):
        if i+1<period:out.append(None);continue
        w=x[i-period+1:i+1];m=sum(w)/period;d=sum(abs(a-m) for a in w)/period
        out.append((v-m)/(.015*d) if d else 0)
    return out

def williams_r(candles,period=14):
    if period<1:raise ValueError("Invalid period")
    out=[]
    for i,c in enumerate(candles):
        if i+1<period:out.append(None);continue
        w=candles[i-period+1:i+1];h=max(a.high for a in w);l=min(a.low for a in w)
        out.append(-100*(h-c.close)/(h-l) if h>l else -50)
    return out

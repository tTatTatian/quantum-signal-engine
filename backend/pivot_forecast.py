"""Historical analog forecasts, not calibrated probabilities or live signals."""
from indicators import atr,rsi
from math import sqrt

def quantile(values,q):
    s=sorted(values);p=q*(len(s)-1);i=int(p)
    return s[i]+(s[min(i+1,len(s)-1)]-s[i])*(p-i)

def forecast(candles,horizon=10,neighbors=40,min_samples=20):
    if not 1<=horizon or not 2<=min_samples<=neighbors:raise ValueError("Invalid settings")
    n=len(candles);a=atr(candles);r=rsi([c.close for c in candles])
    def features(i):
        if i<20 or not a[i] or r[i] is None:return None
        c=candles[i].close
        return (r[i]/100,(c-candles[i-5].close)/a[i]/5,(c-candles[i-20].close)/a[i]/20,a[i]/c)
    if not n or features(n-1) is None:return {"status":"UNAVAILABLE"}
    f=features(n-1);matches=[]
    # Outcomes must finish before the forecast origin. Nonoverlapping windows.
    for i in range(n-1-horizon,19,-horizon):
        x=features(i)
        if x is None:continue
        dist=sqrt(sum((u-v)**2 for u,v in zip(f,x)))
        w=candles[i+1:i+1+horizon];base=candles[i].close
        low=min(range(horizon),key=lambda j:w[j].low);high=max(range(horizon),key=lambda j:w[j].high)
        matches.append((dist,(w[low].low-base)/a[i],(w[high].high-base)/a[i],low+1,high+1))
    selected=sorted(matches,key=lambda x:x[0])[:neighbors]
    if len(selected)<min_samples:return {"status":"UNAVAILABLE","samples":len(selected)}
    base=candles[-1].close;scale=a[-1]
    def zone(k):
        return [max(0,base+scale*quantile([x[k] for x in selected],q)) for q in (.2,.5,.8)]
    return {"status":"RESEARCH_ONLY","origin":candles[-1].end.isoformat(),"horizon_bars":horizon,"samples":len(selected),"low_quantiles":zone(1),"high_quantiles":zone(2),"low_timing_median":quantile([x[3] for x in selected],.5),"high_timing_median":quantile([x[4] for x in selected],.5),"quantile_levels":[.2,.5,.8],"confidence":None,"max_neighbor_distance":max(x[0] for x in selected)}

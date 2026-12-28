"""Research heuristics, not calibrated predictions."""
from indicators import atr,rsi

def adaptive_thresholds(candles,window=50):
    if window<10:raise ValueError("window too short")
    values=rsi([c.close for c in candles]);out=[]
    for i in range(len(values)):
        w=sorted(x for x in values[max(0,i-window):i] if x is not None)
        out.append(None if len(w)<window else {"lower":w[int(.2*(len(w)-1))],"upper":w[int(.8*(len(w)-1))]})
    return out

def range_rejections(candles,window=20):
    if window<2:raise ValueError("window too short")
    out=[]
    for i,c in enumerate(candles):
        if i<window:out.append(None);continue
        w=candles[i-window:i];lo=min(x.low for x in w);hi=max(x.high for x in w)
        out.append({"spring_candidate":c.low<lo<c.close,"upthrust_candidate":c.high>hi>c.close,"range_low":lo,"range_high":hi})
    return out

def volume_confirmation(candles,window=20,volume_kind="unknown"):
    if window<2:raise ValueError("window too short")
    out=[]
    for i,c in enumerate(candles):
        w=candles[max(0,i-window):i]
        if volume_kind!="traded" or len(w)<window or c.volume is None or any(x.volume is None for x in w):
            out.append(None);continue
        avg=sum(x.volume for x in w)/window
        out.append({"relative_volume":c.volume/avg if avg else None,"direction":1 if c.close>c.open else -1 if c.close<c.open else 0})
    return out

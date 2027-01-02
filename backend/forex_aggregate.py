"""Conservative regular FX session aggregation; holidays not assumed."""
from datetime import timedelta
from candles import Candle,bounds
from forex_session import regular_fx_open
def aggregate_fx(rows,frame,as_of):
    minute=timedelta(minutes=1);groups={};seen=set()
    for c in sorted(rows,key=lambda c:c.start):
        if c.start in seen or bounds(c.start,"M1")!=(c.start,c.end):raise ValueError("Invalid minute series")
        seen.add(c.start)
        if c.end>as_of:continue
        a,b=bounds(c.start,frame)
        if b<=as_of:groups.setdefault((a,b),[]).append(c)
    result=[]
    for (a,b),g in groups.items():
        present={c.start for c in g};t=a;valid=True
        while t<b:
            if regular_fx_open(t) and t not in present:valid=False;break
            t+=minute
        if not valid:continue
        result.append(Candle(a,b,g[0].open,max(c.high for c in g),min(c.low for c in g),g[-1].close,None))
    return result

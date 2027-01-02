"""Classify regular FX closures without claiming holiday completeness."""
from datetime import timedelta
from historical_data import acquire
from forex_session import regular_fx_open
def load(path,provider,frame,as_of):
    result=acquire(path,provider,"EUR/USD",frame,as_of)
    rows=result["candles"];closures=[];unknown=[]
    for a,b in zip(rows,rows[1:]):
        if a.end==b.start:continue
        gap=(a.end.isoformat(),b.start.isoformat())
        if frame in ("D1","W1","MN") or b.start-a.end>timedelta(days=4):
            unknown.append(gap);continue
        t=a.end;closed=True
        while t<b.start:
            if regular_fx_open(t):closed=False;break
            t+=timedelta(minutes=1)
        (closures if closed else unknown).append(gap)
    result["regular_weekend_gaps"]=closures
    result["unresolved_gaps"]=unknown
    result["manifest"].update(regular_weekend_count=len(closures),unresolved_gap_count=len(unknown),volume_kind="UNKNOWN",holiday_calendar_verified=False)
    return result

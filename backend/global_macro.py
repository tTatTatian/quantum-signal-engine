"""Point-in-time macro evidence; no automatic directional attribution."""
from dataclasses import dataclass
from datetime import datetime
from math import isfinite,log
from statistics import correlation
SERIES={"DXY","FED_RATE","ECB_RATE","US_2Y","US_10Y","CPI","GOLD","OIL","BTC_DOMINANCE","MONEY_SUPPLY","CENTRAL_BANK_ASSETS"}
@dataclass(frozen=True)
class Observation:
    series:str
    source:str
    unit:str
    period:datetime
    observed_at:datetime
    value:float
    def __post_init__(self):
        if self.series not in SERIES or not isfinite(self.value) or any(t.utcoffset() is None for t in (self.period,self.observed_at)) or self.period>self.observed_at:raise ValueError("Invalid observation")
def series_context(rows,as_of):
    if as_of.utcoffset() is None:raise ValueError("Invalid time")
    groups={}
    for r in sorted(rows,key=lambda x:x.observed_at):
        if r.observed_at<=as_of:groups.setdefault((r.series,r.source,r.unit),{})[r.period]=r
    output=[]
    for (series,source,unit),versions in groups.items():
        ordered=sorted(versions.values(),key=lambda x:x.period)
        last=ordered[-1]
        output.append({"series":series,"source":source,"unit":unit,"value":last.value,"change":last.value-ordered[-2].value if len(ordered)>1 else None,"period":last.period.isoformat(),"observed_at":last.observed_at.isoformat(),"age_seconds":(as_of-last.period).total_seconds()})
    return {"status":"RESEARCH_ONLY","series":output,"direction":None,"coverage_verified":False}
def cross_asset(a,b,as_of,min_samples=20):
    if as_of.utcoffset() is None or min_samples<3:raise ValueError("Invalid settings")
    def returns(rows):
        out={}
        closed=[c for c in rows if c.end<=as_of]
        if any(x.end>y.start for x,y in zip(closed,closed[1:])):raise ValueError("Unordered candles")
        for x,y in zip(closed,closed[1:]):
            if x.end==y.start and x.close>0 and y.close>0:out[(y.start,y.end)]=log(y.close/x.close)
        return out
    x,y=returns(a),returns(b);keys=sorted(x.keys()&y.keys())
    if len(keys)<min_samples:return {"status":"UNAVAILABLE","samples":len(keys)}
    try:c=correlation([x[k] for k in keys],[y[k] for k in keys])
    except (ValueError,ArithmeticError):c=None
    return {"status":"RESEARCH_ONLY","samples":len(keys),"correlation":c,"causal_attribution":False,"confidence":None}

"""Comparable observed flows; no attribution of intent or manipulation."""
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from statistics import median

@dataclass(frozen=True)
class Flow:
    source:str
    event_id:str
    asset:str
    metric:str
    unit:str
    observed_at:datetime
    event_at:datetime
    value:float
    def __post_init__(self):
        if any(t.utcoffset() is None for t in (self.observed_at,self.event_at)) or self.event_at>self.observed_at:raise ValueError("Invalid chronology")
        if not isfinite(self.value):raise ValueError("Invalid value")

def anomaly(current,history,as_of,min_samples=20):
    if as_of.utcoffset() is None or min_samples<3:raise ValueError("Invalid settings")
    if current.observed_at>as_of:return {"status":"UNAVAILABLE"}
    key=lambda x:(x.source,x.asset,x.metric,x.unit)
    unique={}
    for x in sorted(history,key=lambda x:x.observed_at):
        if key(x)==key(current) and x.event_at<current.event_at and x.observed_at<current.observed_at and x.event_id!=current.event_id:unique[x.event_id]=x
    values=[x.value for x in unique.values()]
    if len(values)<min_samples:return {"status":"UNAVAILABLE","samples":len(values)}
    center=median(values);mad=median(abs(x-center) for x in values)
    score=.67448975*(current.value-center)/mad if mad>0 else None
    return {"status":"RESEARCH_ONLY","samples":len(values),"value":current.value,"baseline_median":center,"robust_score":score,"unusual":abs(score)>=3.5 if score is not None else None,"intent":None,"direction":None,"confidence":None}

def depth_change(previous,current):
    if (previous.source,previous.asset,previous.metric,previous.unit)!=(current.source,current.asset,current.metric,current.unit):raise ValueError("Incomparable snapshots")
    if previous.event_at>=current.event_at or previous.observed_at>current.observed_at or previous.value<=0 or current.value<0:raise ValueError("Invalid snapshots")
    change=current.value/previous.value-1
    return {"status":"RESEARCH_ONLY","fractional_change":change,"depth_reduction_candidate":change<=-.5,"intent":None,"cause":None}

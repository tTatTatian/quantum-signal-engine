"""Point-in-time external risk evidence; no inference of private intentions."""
from dataclasses import dataclass
from datetime import datetime,timedelta
from math import isfinite

@dataclass(frozen=True)
class Event:
    event_id:str
    source:str
    observed_at:datetime
    event_at:datetime
    category:str
    markets:tuple[str,...]
    importance:int
    actual:float|None=None
    consensus:float|None=None
    surprise_scale:float|None=None
    def __post_init__(self):
        if any(t.utcoffset() is None for t in (self.observed_at,self.event_at)):raise ValueError("Timezone required")
        if self.importance not in (1,2,3):raise ValueError("Invalid importance")
        if any(v is not None and not isfinite(v) for v in (self.actual,self.consensus,self.surprise_scale)):raise ValueError("Invalid value")
        if self.surprise_scale is not None and self.surprise_scale<=0:raise ValueError("Invalid scale")

def event_context(events,market,as_of,window_minutes=60):
    if as_of.utcoffset() is None or window_minutes<1:raise ValueError("Invalid time")
    latest={}
    for e in sorted(events,key=lambda e:e.observed_at):
        if e.observed_at<=as_of and market in e.markets:latest[(e.source,e.event_id)]=e
    window=timedelta(minutes=window_minutes)
    relevant=[]
    for e in latest.values():
        if abs(e.event_at-as_of)>window:continue
        released=e.event_at<=as_of
        surprise=(e.actual-e.consensus)/e.surprise_scale if released and all(v is not None for v in (e.actual,e.consensus,e.surprise_scale)) else None
        relevant.append({"id":e.event_id,"source":e.source,"category":e.category,"importance":e.importance,"scheduled_at":e.event_at.isoformat(),"released":released,"standardized_surprise":surprise})
    return {"status":"RESEARCH_ONLY","events":relevant,"high_event_risk":any(e["importance"]==3 for e in relevant),"direction":None,"coverage_verified":False}

def liquidity_change(previous,current):
    """Comparable depth snapshots in identical price bands and venue."""
    if not all(isfinite(v) and v>=0 for v in (previous,current)) or previous==0:raise ValueError("Invalid depth")
    change=(current-previous)/previous
    return {"relative_change":change,"withdrawal_candidate":change<=-.5,"intent":"UNKNOWN","status":"RESEARCH_ONLY"}

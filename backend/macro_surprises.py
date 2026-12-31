"""Comparable release values only; no automatic directional inference."""
import re
from math import isfinite
from datetime import datetime
from macro_intelligence import timestamp

def parse(value):
    if value is None or isinstance(value,bool):return None
    m=re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(%|K|M|B|T)?",str(value).strip(),re.I)
    if not m:return None
    suffix=(m[2] or "").upper()
    n=float(m[1])*{"":1,"%":1,"K":1e3,"M":1e6,"B":1e9,"T":1e12}[suffix]
    return (n,"PERCENT" if suffix=="%" else "NUMBER") if isfinite(n) else None

def difference(a,b):
    x,y=parse(a),parse(b)
    return x[0]-y[0] if x is not None and y is not None and x[1]==y[1] else None

def release_evidence(record,as_of):
    if as_of.utcoffset() is None:raise ValueError("Timezone required")
    observed=timestamp(record["observed_at"])
    if observed>as_of:return None
    p=record["payload"];scheduled=timestamp(p["Date"])
    released=scheduled<=as_of and parse(p.get("Actual")) is not None
    return {"id":str(p["CalendarId"]),"source":record["source"],"version":record.get("version"),"observed_at":observed.isoformat(),"scheduled_at":scheduled.isoformat(),"event":p.get("Event"),"country":p.get("Country"),"unit":p.get("Unit"),"actual":p.get("Actual") if released else None,"forecast":p.get("Forecast"),"previous":p.get("Previous"),"revised":p.get("Revised"),"surprise":difference(p.get("Actual"),p.get("Forecast")) if released else None,"revision_delta":difference(p.get("Previous"),p.get("Revised")) if released else None,"seconds_until_event":(scheduled-as_of).total_seconds(),"released":released,"direction":None,"status":"RESEARCH_ONLY"}

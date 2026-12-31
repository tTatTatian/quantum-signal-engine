"""Monitor completed predictions; never automatically promote a replacement model."""
from math import isfinite
def monitor(rows,scope,version,as_of,window=50,brier_delta=.05,return_delta=.25):
    if as_of.utcoffset() is None or window<20 or not all(isfinite(x) and x>0 for x in (brier_delta,return_delta)):raise ValueError("Invalid settings")
    selected=[];seen=set()
    for r in rows:
        if r["scope"]!=scope or r["version"]!=version:continue
        origin,end=r["origin"],r["outcome_available_at"]
        if origin.utcoffset() is None or end.utcoffset() is None or end<=origin:raise ValueError("Invalid chronology")
        if end>as_of:continue
        if r["id"] in seen:raise ValueError("Duplicate outcome")
        seen.add(r["id"])
        p,y,v=r["probability"],r["outcome"],r["net_r"]
        if not isfinite(p) or not 0<=p<=1 or y not in (0,1) or not isfinite(v):raise ValueError("Invalid outcome")
        selected.append(r)
    selected.sort(key=lambda r:r["origin"])
    if len(selected)<2*window:return {"status":"UNAVAILABLE","samples":len(selected),"promotion_allowed":False}
    recent=selected[-window:];cutoff=recent[0]["origin"]
    baseline=[r for r in selected[:-window] if r["outcome_available_at"]<cutoff][-window:]
    if len(baseline)<window:return {"status":"UNAVAILABLE","reason":"INSUFFICIENT_PURGED_BASELINE","promotion_allowed":False}
    def metrics(rs):
        return {"brier":sum((r["probability"]-r["outcome"])**2 for r in rs)/len(rs),"mean_net_r":sum(r["net_r"] for r in rs)/len(rs)}
    a,b=metrics(baseline),metrics(recent)
    reasons=[]
    if b["brier"]-a["brier"]>=brier_delta:reasons.append("CALIBRATION_DEGRADATION")
    if a["mean_net_r"]-b["mean_net_r"]>=return_delta:reasons.append("RETURN_DEGRADATION")
    return {"status":"RESEARCH_ONLY","scope":scope,"version":version,"baseline":a,"recent":b,"drift_reasons":reasons,"retraining_eligible":bool(reasons),"review_required":bool(reasons),"promotion_allowed":False,"signal":"WAIT","confidence":None}

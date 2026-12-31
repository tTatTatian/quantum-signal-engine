"""Transparent preliminary ranking; not a calibrated probability."""
from datetime import datetime
from math import isfinite
def rank(plans,price,atr,as_of,cost_bps=10,min_rr=1.2):
    if as_of.utcoffset() is None or not all(isfinite(x) for x in (price,atr,cost_bps,min_rr)) or min(price,atr,min_rr)<=0 or cost_bps<0:raise ValueError("Invalid settings")
    output=[]
    for p in plans:
        side=p["side"];lo,hi=p["entry_zone"];stop=p["stop"];targets=p["exit_targets"]
        if side not in ("BUY","SELL") or not targets or not all(isfinite(x) and x>0 for x in (lo,hi,stop,*targets)) or lo>hi:raise ValueError("Invalid plan")
        expiry=datetime.fromisoformat(p["expires_at"])
        if expiry.utcoffset() is None:raise ValueError("Invalid expiry")
        entry=hi if side=="BUY" else lo
        sign=1 if side=="BUY" else -1
        risk=sign*(entry-stop);reward=sign*(targets[0]-entry)
        cost=entry*cost_bps/10000
        rr=(reward-cost)/(risk+cost) if risk>0 and reward>0 else None
        distance=max(lo-price,price-hi,0)/atr
        reasons=list(p.get("fusion_reasons",[]))
        if p.get("fusion_status")!="RESEARCH_CANDIDATE":reasons.append("FUSION_NOT_ELIGIBLE")
        if expiry<=as_of:reasons.append("EXPIRED")
        if rr is None or rr<min_rr:reasons.append("INSUFFICIENT_NET_RR")
        if (side=="BUY" and stop>=lo) or (side=="SELL" and stop<=hi):reasons.append("INVALID_ZONE_RISK")
        pivot=p.get("smart_pivot") or {}
        strength=pivot.get("evidence_score") if p["type"] in ("PIVOT","EXTREME_PIVOT") else None
        if strength is not None and not isfinite(strength):raise ValueError("Invalid pivot strength")
        # Common ranking factors only, avoiding unfair pivot-only bonuses.
        score=.6*min(max(rr or 0,0)/3,1)+.4/(1+distance)
        output.append({**p,"net_rr_first_target":rr,"distance_atr":distance,"pivot_evidence_score":strength,"ranking_score":None if reasons else score,"ranking_reasons":reasons,"estimated_roundtrip_cost_bps":cost_bps,"confidence":None,"signal":"WAIT"})
    return sorted(output,key=lambda p:(p["ranking_score"] is not None,p["ranking_score"] or 0),reverse=True)

"""Preserve structural zones; fusion gates research plans without moving pivots."""
from math import isfinite
from datetime import datetime
def integrate(master,plans,pivot_events,as_of):
    if as_of.utcoffset() is None:raise ValueError("Invalid time")
    if datetime.fromisoformat(master["as_of"])!=as_of:raise ValueError("Snapshot mismatch")
    active={}
    # Caller must supply pivot events calculated from closed candles at as_of.
    for event in pivot_events:
        zone=event["zone"];side=zone["side"]
        if event["event"]=="CREATED":active[side]=zone
        elif event["event"] in ("INVALIDATED","SUPERSEDED"):active.pop(side,None)
    results=[]
    for plan in plans:
        side=plan["side"]
        if side not in ("BUY","SELL"):raise ValueError("Invalid side")
        lo,hi=plan["entry_zone"];stop=plan["stop"];targets=plan["exit_targets"]
        if not all(isfinite(v) and v>0 for v in [lo,hi,stop,*targets]) or lo>hi:raise ValueError("Invalid prices")
        reasons=list(master.get("blocked_reasons",[]))
        expiry=datetime.fromisoformat(plan["expires_at"])
        if expiry.utcoffset() is None or expiry<=as_of:reasons.append("EXPIRED")
        expected="BULLISH_CANDIDATE" if side=="BUY" else "BEARISH_CANDIDATE"
        if master.get("scenario")!=expected:reasons.append("FUSION_NOT_ALIGNED")
        if not targets or (side=="BUY" and not (stop<lo<=hi<min(targets))) or (side=="SELL" and not (max(targets)<lo<=hi<stop)):reasons.append("INVALID_RISK_GEOMETRY")
        zone=active.get(side)
        if plan["type"] in ("PIVOT","EXTREME_PIVOT"):
            if zone is None:reasons.append("NO_ACTIVE_SMART_PIVOT")
            elif max(lo,zone["low"])>min(hi,zone["high"]):reasons.append("PIVOT_ZONE_NOT_ALIGNED")
        results.append({**plan,"smart_pivot":zone,"fusion_status":"BLOCKED" if reasons else "RESEARCH_CANDIDATE","fusion_reasons":reasons,"signal":"WAIT","confidence":None})
    return {"market":master["market"],"timeframe":master["timeframe"],"status":"RESEARCH_ONLY","plans":results,"signal":"WAIT"}

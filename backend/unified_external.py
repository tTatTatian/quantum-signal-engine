"""Independent external evidence snapshots; never promote unvalidated signals."""
from datetime import datetime
from math import isfinite
MARKETS=("EUR/USD","ETH/USD","ETH/BTC")
FRAMES=("M1","M5","M15","M30","H1","H4","D1","W1","MN")
GROUPS=("calendar","news","geopolitics","flows","orderbook","derivatives","stablecoins","macro")
def assess(market,frame,records,as_of):
    if market not in MARKETS or frame not in FRAMES or as_of.utcoffset() is None:raise ValueError("Invalid context")
    selected={}
    for r in records:
        if r["market"]!=market or r["timeframe"]!=frame or r["group"] not in GROUPS:continue
        observed=r["observed_at"];expires=r["expires_at"]
        if any(t.utcoffset() is None for t in (observed,expires)) or expires<=observed:raise ValueError("Invalid chronology")
        if observed>as_of:continue
        group=r["group"]
        if group not in selected or observed>selected[group]["observed_at"]:selected[group]=r
        elif observed==selected[group]["observed_at"] and r!=selected[group]:raise ValueError("Conflicting snapshot")
    groups={};scores=[];risks=[]
    for g in GROUPS:
        r=selected.get(g)
        if r is None:groups[g]={"status":"MISSING"};continue
        fresh=as_of<r["expires_at"]
        verified=r.get("verified") is True
        score=r.get("score")
        if score is not None and (not isfinite(score) or not -1<=score<=1):raise ValueError("Invalid score")
        status="STALE" if not fresh else "FRESH_VERIFIED" if verified else "UNVERIFIED"
        groups[g]={"status":status,"source":r.get("source"),"observed_at":r["observed_at"].isoformat(),"score":score if fresh and verified else None}
        if fresh and r.get("high_risk") is True:risks.append(g)
        if fresh and verified and score is not None:scores.append(score)
    coverage=sum(v["status"]=="FRESH_VERIFIED" for v in groups.values())/len(GROUPS)
    conflict=any(s>=.5 for s in scores) and any(s<=-.5 for s in scores)
    return {"market":market,"timeframe":frame,"as_of":as_of.isoformat(),"groups":groups,"coverage":coverage,"directional_coverage":len(scores)/len(GROUPS),"contradiction":conflict,"risk_groups":risks,"research_score":sum(scores)/len(scores) if scores else None,"status":"RESEARCH_ONLY","signal":"WAIT","confidence":None}

"""Research-only evidence aggregation with family caps and historical correlation discounts."""
from math import isfinite,sqrt
from strategy_engine import MARKETS,FRAMES
FAMILIES=("momentum","trend","structure","volume","external","ml")
def optimize(market,frame,evidence,history,as_of,min_samples=100):
    if market not in MARKETS or frame not in FRAMES or as_of.utcoffset() is None or min_samples<100:raise ValueError("Invalid scope")
    groups={};seen=set()
    for e in evidence:
        if e.get("market")!=market or e.get("timeframe")!=frame or e.get("family") not in FAMILIES:continue
        t=e["observed_at"];expiry=e["expires_at"]
        if t.utcoffset() is None or expiry.utcoffset() is None or not t<=as_of<expiry or e.get("verified") is not True:continue
        key=e["id"];v=e["score"]
        if key in seen:raise ValueError("Duplicate evidence")
        seen.add(key)
        if not isfinite(v) or not -1<=v<=1:continue
        groups.setdefault(e["family"],[]).append(v)
    scores={k:sum(v)/len(v) for k,v in groups.items()}
    paired={}
    for row in history:
        if row.get("market")!=market or row.get("timeframe")!=frame:continue
        t=row["observed_at"]
        if t.utcoffset() is None or t>=as_of or row.get("point_in_time_verified") is not True:continue
        if t in paired:raise ValueError("Duplicate historical origin")
        paired[t]=row["scores"]
    def corr(a,b):
        pairs=[(r[a],r[b]) for r in paired.values() if a in r and b in r and all(isfinite(r[k]) and -1<=r[k]<=1 for k in (a,b))]
        if len(pairs)<min_samples:return None
        x,y=zip(*pairs);mx=sum(x)/len(x);my=sum(y)/len(y)
        dx=[v-mx for v in x];dy=[v-my for v in y];den=sqrt(sum(v*v for v in dx)*sum(v*v for v in dy))
        return sum(u*v for u,v in zip(dx,dy))/den if den else None
    correlations={};discount={k:1. for k in scores};missing=False
    keys=sorted(scores)
    for i,a in enumerate(keys):
        for b in keys[i+1:]:
            c=corr(a,b);correlations[a+"|"+b]=c
            if c is None:missing=True;continue
            if abs(c)>=.7:
                discount[a]+=abs(c);discount[b]+=abs(c)
    weights={k:1/v for k,v in discount.items()};total=sum(weights.values())
    weights={k:v/total for k,v in weights.items()} if total else {}
    conflict=any(v>=.5 for v in scores.values()) and any(v<=-.5 for v in scores.values())
    coverage=len(scores)/len(FAMILIES)
    score=sum(scores[k]*weights[k] for k in scores) if weights and not missing and not conflict and coverage>=.75 else None
    return {"market":market,"timeframe":frame,"family_scores":scores,"weights":weights,"correlations":correlations,"correlation_coverage_complete":not missing and len(keys)>=2,"coverage":coverage,"contradiction":conflict,"research_score":score,"signal":"WAIT","confidence":None,"promotion_allowed":False}

"""Fixed-bin empirical calibration for one explicitly scoped binary outcome."""
from math import isfinite
def calibrate(rows,scope,cutoff,as_of,bins=10,min_bin=30):
    if cutoff.utcoffset() is None or as_of.utcoffset() is None or cutoff>=as_of or not 2<=bins<=20 or min_bin<2:raise ValueError("Invalid settings")
    train=[[] for _ in range(bins)];test=[];seen=set()
    for r in rows:
        if r["scope"]!=scope:continue
        origin,end=r["origin"],r["outcome_available_at"]
        if origin.utcoffset() is None or end.utcoffset() is None or end<=origin:raise ValueError("Invalid chronology")
        if end>as_of:continue
        p,y=r["probability"],r["outcome"]
        if not isfinite(p) or not 0<=p<=1 or y not in (0,1):raise ValueError("Invalid prediction")
        if r["id"] in seen:raise ValueError("Duplicate prediction")
        seen.add(r["id"])
        idx=min(bins-1,int(p*bins))
        if end<cutoff:train[idx].append(y)
        elif origin>=cutoff:test.append((idx,p,y))
    table=[{"bin":i,"samples":len(v),"estimate":sum(v)/len(v) if len(v)>=min_bin else None} for i,v in enumerate(train)]
    pairs=[(p,table[i]["estimate"],y) for i,p,y in test if table[i]["estimate"] is not None]
    n=len(pairs)
    return {"status":"RESEARCH_ONLY","scope":scope,"bins":table,"holdout_samples":len(test),"covered_samples":n,"raw_brier":sum((p-y)**2 for p,c,y in pairs)/n if n else None,"calibrated_brier":sum((c-y)**2 for p,c,y in pairs)/n if n else None,"coverage":n/len(test) if test else 0,"confidence":None,"independence_verified":False,"upstream_causality_verified":False}

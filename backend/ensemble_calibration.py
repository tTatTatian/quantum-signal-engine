"""Fixed-bin calibration with separate calibration and evaluation periods."""
from math import isfinite
def calibrate(scope,version,rows,split,as_of,bins=10,min_bin=30):
    if not 2<=bins<=100 or min_bin<1 or split.utcoffset() is None or as_of.utcoffset() is None or split>=as_of:raise ValueError("Invalid settings")
    counts=[0]*bins;hits=[0]*bins;test=[];seen=set()
    for r in rows:
        if r["scope"]!=scope or r["version"]!=version:continue
        o,e=r["origin"],r["outcome_available_at"]
        if o.utcoffset() is None or e.utcoffset() is None or o>=e:raise ValueError("Invalid chronology")
        if e>as_of:continue
        if o in seen:raise ValueError("Duplicate origin")
        seen.add(o)
        p,y=r["probability"],r["outcome"]
        if not isfinite(p) or not 0<=p<=1 or y not in (0,1):raise ValueError("Invalid prediction")
        if r.get("out_of_sample") is not True:continue
        i=min(bins-1,int(p*bins))
        if e<split:counts[i]+=1;hits[i]+=y
        elif o>=split:test.append((i,p,y))
    rates=[hits[i]/n if n>=min_bin else None for i,n in enumerate(counts)]
    covered=[(rates[i],p,y) for i,p,y in test if rates[i] is not None]
    n=len(covered)
    return {"scope":scope,"version":version,"bins":bins,"rates":rates,"counts":counts,"available_at":as_of,"holdout_samples":len(test),"covered_samples":n,"coverage":n/len(test) if test else 0,"raw_brier":sum((p-y)**2 for q,p,y in covered)/n if n else None,"calibrated_brier":sum((q-y)**2 for q,p,y in covered)/n if n else None,"promotion_allowed":False}
def apply(report,scope,version,probability,as_of):
    if report["scope"]!=scope or report["version"]!=version or report["available_at"]>as_of or not isfinite(probability) or not 0<=probability<=1:return None
    return report["rates"][min(report["bins"]-1,int(probability*report["bins"]))]

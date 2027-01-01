"""Propose bounded research weights from completed out-of-sample evidence."""
from math import isfinite
def propose(market,frame,side,records,as_of,min_samples=50,min_folds=5):
    if as_of.utcoffset() is None or side not in ("BUY","SELL") or min_samples<1 or min_folds<2:raise ValueError("Invalid context")
    latest={}
    for r in records:
        if (r["market"],r["timeframe"],r["side"])!=(market,frame,side):continue
        t=r["available_at"]
        if t.utcoffset() is None:raise ValueError("Invalid timestamp")
        if t>as_of:continue
        k=r["strategy"]
        if k in latest and t==latest[k]["available_at"] and r!=latest[k]:raise ValueError("Conflicting evidence")
        if k not in latest or t>latest[k]["available_at"]:latest[k]=r
    scores={};excluded={}
    for k,r in latest.items():
        v=r["mean_net_r"];d=r["drawdown_r"]
        if not all(isfinite(x) for x in (v,d)) or d<0:raise ValueError("Invalid metrics")
        if r.get("out_of_sample") is not True or r["samples"]<min_samples or r["folds"]<min_folds:excluded[k]="INSUFFICIENT_VALIDATION"
        elif r.get("drift") is not False or r.get("degradation") is not False:excluded[k]="REVIEW_REQUIRED"
        elif v<=0:excluded[k]="NONPOSITIVE_RETURN"
        else:scores[k]=min(1.,v)/(1+d)
    total=sum(scores.values())
    weights={k:v/total for k,v in scores.items()} if total else {}
    return {"status":"RESEARCH_ONLY","market":market,"timeframe":frame,"side":side,"proposed_weights":weights,"excluded":excluded,"as_of":as_of.isoformat(),"promotion_allowed":False,"confidence":None,"signal":"WAIT"}

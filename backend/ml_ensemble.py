"""Combine research predictions without authorizing operational signals."""
from math import isfinite
def combine(scope,records,as_of,min_samples=100,min_folds=5,max_spread=.25):
    if as_of.utcoffset() is None or min_samples<1 or min_folds<1 or not 0<max_spread<=1:raise ValueError("Invalid settings")
    latest={}
    for r in records:
        if r["scope"]!=scope:continue
        t=r["observed_at"]
        if t.utcoffset() is None or t>as_of:continue
        name=r["algorithm"]
        if name not in ("logistic","lightgbm","xgboost"):continue
        if name in latest and t==latest[name]["observed_at"] and r!=latest[name]:raise ValueError("Conflicting prediction")
        if name not in latest or t>latest[name]["observed_at"]:latest[name]=r
    accepted={};excluded={}
    for name,r in latest.items():
        p=r["probability"];b=r["brier"];base=r["baseline_brier"]
        if r["expires_at"]<=as_of or r["validation_available_at"]>r["observed_at"] or r.get("calibrated") is not True or r.get("out_of_sample") is not True or r.get("drift") is not False or r["samples"]<min_samples or r["folds"]<min_folds or not all(isfinite(v) and 0<=v<=1 for v in (p,b,base)) or b>=base:
            excluded[name]="INSUFFICIENT_OR_STALE_VALIDATION";continue
        accepted[name]=(p,base-b)
    out={"scope":scope,"signal":"WAIT","confidence":None,"promotion_allowed":False,"excluded":excluded,"models":list(sorted(accepted))}
    if len(accepted)<2:return {**out,"status":"INSUFFICIENT_MODELS","probability":None}
    ps=[p for p,w in accepted.values()];spread=max(ps)-min(ps)
    if spread>max_spread or (min(ps)<.4 and max(ps)>.6):return {**out,"status":"DISAGREEMENT","spread":spread,"probability":None}
    total=sum(w for p,w in accepted.values())
    weights={n:w/total for n,(p,w) in accepted.items()}
    return {**out,"status":"RESEARCH_ONLY","spread":spread,"weights":weights,"probability":sum(accepted[n][0]*w for n,w in weights.items()),"ensemble_calibrated":False}

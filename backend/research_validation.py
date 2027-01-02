"""Research diagnostics; never substitute fold scores for individual returns."""
from math import isfinite
from parameter_stability import assess
from robustness import stress
def validate(report,returns,as_of):
    if as_of.utcoffset() is None:raise ValueError("Invalid time")
    stability=assess(report["folds"])
    scope=tuple(report[k] for k in ("market","timeframe","side","entry_strategy"))
    rows=[];seen=set()
    for r in returns:
        if tuple(r.get(k) for k in ("market","timeframe","side","entry_strategy"))!=scope:continue
        if r.get("out_of_sample") is not True or r.get("costs_included") is not True:continue
        o=r["origin"];end=r["outcome_available_at"]
        if o.utcoffset() is None or end.utcoffset() is None or not o<end<=as_of:continue
        if o in seen:raise ValueError("Duplicate held-out origin")
        seen.add(o)
        if not isfinite(r["net_r"]):raise ValueError("Invalid return")
        rows.append(r)
    rows.sort(key=lambda r:r["origin"])
    clean=[]
    for r in rows:
        if not clean or r["origin"]>=clean[-1]["outcome_available_at"]:clean.append(r)
    values=[r["net_r"] for r in clean]
    scenarios={str(cost):stress(values,extra_cost_r=cost,trials=500) for cost in (0.,.05,.1)}
    return {"scope":scope,"stability":stability,"stress":scenarios,"heldout_samples":len(values),"excluded_overlap":len(rows)-len(clean),"holdout_provenance_verified":False,"calibration_completed":False,"promotion_allowed":False,"signal":"WAIT"}

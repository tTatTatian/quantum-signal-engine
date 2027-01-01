"""Research eligibility only; never grants operational signal authorization."""
from math import isfinite
def assess(scope,version,evidence,as_of):
    if as_of.utcoffset() is None:raise ValueError("Timezone required")
    reasons=[]
    required=("performance","calibration","stability","drift","external")
    for kind in required:
        e=evidence.get(kind)
        if not e or e.get("scope")!=scope or e.get("version")!=version:
            reasons.append(kind+":MISSING_OR_SCOPE");continue
        t=e.get("available_at");expiry=e.get("expires_at")
        if t is None or expiry is None or t.utcoffset() is None or expiry.utcoffset() is None or not t<=as_of<expiry:
            reasons.append(kind+":STALE_OR_FUTURE");continue
        def number(k,lo,hi):
            v=e.get(k)
            return isinstance(v,(int,float)) and not isinstance(v,bool) and isfinite(v) and lo<=v<=hi
        ok=False
        if kind=="performance":
            ok=e.get("out_of_sample") is True and number("folds",5,100000) and number("samples",100,100000000) and number("mean_net_r",1e-12,100000) and e.get("costs_included") is True
        elif kind=="calibration":
            ok=number("coverage",.8,1) and number("covered_samples",100,100000000) and number("calibrated_brier",0,1) and number("baseline_brier",0,1) and e["calibrated_brier"]<e["baseline_brier"]
        elif kind=="stability":
            ok=number("positive_fold_fraction",.6,1) and e.get("degradation") is False
        elif kind=="drift":ok=e.get("drift") is False and e.get("monitoring_ready") is True
        elif kind=="external":ok=number("coverage",.75,1) and e.get("contradiction") is False and e.get("high_risk") is False
        if not ok:reasons.append(kind+":FAILED")
    return {"scope":scope,"version":version,"status":"BLOCKED" if reasons else "RESEARCH_ELIGIBLE","reasons":reasons,"signal":"WAIT","operational_authorized":False,"promotion_allowed":False}

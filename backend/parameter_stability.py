"""Descriptive diagnostics for comparable higher-is-better fold scores."""
from math import isfinite
from statistics import median
import json
from collections import Counter
def assess(folds,min_folds=5):
    if min_folds<2:raise ValueError("Invalid minimum")
    valid=[];last_end=None
    for f in folds:
        start,end=f["test"]
        if start>=end or (last_end is not None and start<last_end):raise ValueError("Overlapping or unordered tests")
        last_end=end
        v=f.get("validation_score");t=f.get("test_score")
        if v is None or t is None:continue
        if not isfinite(v) or not isfinite(t):raise ValueError("Invalid score")
        valid.append((v,t,json.dumps(f["config"],sort_keys=True,allow_nan=False)))
    if len(valid)<min_folds:return {"status":"UNAVAILABLE","folds":len(valid),"confidence":None}
    vals=[v for v,t,c in valid];tests=[t for v,t,c in valid]
    counts=Counter(c for v,t,c in valid)
    gaps=[v-t for v,t,c in valid]
    switches=sum(a[2]!=b[2] for a,b in zip(valid,valid[1:]))
    return {"status":"RESEARCH_ONLY","folds":len(valid),"median_validation":median(vals),"median_test":median(tests),"worst_test":min(tests),"positive_test_fraction":sum(t>0 for t in tests)/len(tests),"median_degradation":median(gaps),"test_mad":median(abs(t-median(tests)) for t in tests),"dominant_config_fraction":max(counts.values())/len(valid),"config_switch_fraction":switches/(len(valid)-1),"degradation_flag":median(gaps)>0 and median(tests)<=0,"overfitting_proven":False,"confidence":None}

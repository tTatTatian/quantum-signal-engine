"""Evaluate fixed candidate configurations on chronological disjoint test windows."""
from math import isfinite
def folds(n,train,validation,test,embargo=0):
    if min(train,validation,test)<1 or embargo<0:raise ValueError("Invalid windows")
    start=0
    while start+train+validation+test+2*embargo<=n:
        a=start+train;b=a+embargo;c=b+validation;d=c+embargo
        yield ((start,a),(b,c),(d,d+test))
        start+=test
def evaluate(rows,configs,fit,score,train,validation,test,embargo=0):
    """Rows require origin and outcome_available_at; callbacks must be causal.
    score returns a finite scalar or None for insufficient evidence."""
    if not configs:raise ValueError("No configurations")
    if any(r["origin"].utcoffset() is None or r["outcome_available_at"].utcoffset() is None or r["outcome_available_at"]<r["origin"] for r in rows):raise ValueError("Invalid chronology")
    if any(a["origin"]>=b["origin"] for a,b in zip(rows,rows[1:])):raise ValueError("Require unique ordered origins")
    results=[]
    for tr,va,te in folds(len(rows),train,validation,test,embargo):
        def purged(window,cutoff):
            return [r for r in rows[window[0]:window[1]] if r["outcome_available_at"]<cutoff]
        training=purged(tr,rows[va[0]]["origin"])
        validating=purged(va,rows[te[0]]["origin"])
        if not training or not validating:continue
        candidates=[]
        for config in configs:
            model=fit(config,training)
            value=score(model,validating)
            if value is not None and isfinite(value):candidates.append((value,config,model))
        if not candidates:continue
        value,config,model=max(candidates,key=lambda x:x[0])
        # No test data participates in selection. Exclude outcomes extending past test window.
        cutoff=rows[te[1]]["origin"] if te[1]<len(rows) else None
        testing=purged(te,cutoff) if cutoff else [r for r in rows[te[0]:te[1]] if r["outcome_available_at"]<=rows[-1]["origin"]]
        metric=score(model,testing) if testing else None
        results.append({"train":tr,"validation":va,"test":te,"config":config,"validation_score":value,"test_score":metric if metric is not None and isfinite(metric) else None,"counts":[len(training),len(validating),len(testing)]})
    return {"status":"RESEARCH_ONLY","folds":results,"confidence":None,"callback_causality_verified":False}

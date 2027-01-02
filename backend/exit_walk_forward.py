"""Walk-forward selection on paired completed hypothetical exit outcomes."""
from math import isfinite
from walk_forward import evaluate
from strategy_engine import MARKETS,FRAMES
POLICIES=("FIXED_TARGETS","EXHAUSTION","STRUCTURAL","ADAPTIVE","PARTIAL_TRAILING")
def optimize(market,frame,side,entry_strategy,records,as_of,train=100,validation=50,test=50,embargo=5,min_completed=20):
    if market not in MARKETS or frame not in FRAMES or side not in ("BUY","SELL") or as_of.utcoffset() is None or min_completed<2:raise ValueError("Invalid scope")
    grouped={}
    for r in records:
        if (r.get("market"),r.get("timeframe"),r.get("side"),r.get("entry_strategy"))!=(market,frame,side,entry_strategy):continue
        if r.get("complete") is not True or r.get("filled") is not True or r.get("policy") not in POLICIES:continue
        o=r["origin"];end=r["outcome_available_at"]
        if o.utcoffset() is None or end.utcoffset() is None or not o<end<=as_of:continue
        v=r["net_r"]
        if not isfinite(v):continue
        g=grouped.setdefault(o,{})
        if r["policy"] in g:raise ValueError("Duplicate policy outcome")
        g[r["policy"]]=(end,v)
    rows=[]
    for o,g in sorted(grouped.items()):
        if not all(p in g for p in POLICIES):continue
        rows.append({"origin":o,"outcome_available_at":max(g[p][0] for p in POLICIES),"returns":{p:g[p][1] for p in POLICIES}})
    # Exclude overlapping positions across all compared policies.
    clean=[]
    for r in rows:
        if not clean or r["origin"]>=clean[-1]["outcome_available_at"]:clean.append(r)
    def score(policy,subset):
        if len(subset)<min_completed:return None
        values=[r["returns"][policy] for r in subset];equity=peak=dd=0.
        for v in values:
            equity+=v;peak=max(peak,equity);dd=max(dd,peak-equity)
        return (sum(values)/len(values))/(1+dd)
    result=evaluate(clean,POLICIES,lambda config,training:config,score,train,validation,test,embargo)
    return {**result,"market":market,"timeframe":frame,"side":side,"entry_strategy":entry_strategy,"paired_samples":len(clean),"excluded_overlap":len(rows)-len(clean),"promotion_allowed":False,"signal":"WAIT","cost_evidence_independently_verified":False}

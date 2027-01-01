"""Select research candidates on validation evidence, never on holdout results."""
from math import isfinite
from strategy_engine import MARKETS,FRAMES
ENTRIES=("EXTREME_PIVOT","PIVOT","MOMENTUM","PULLBACK","BREAKOUT","RETEST","REVERSAL","LIQUIDITY_SWEEP","CONTINUATION")
EXITS=("FIXED_TARGETS","PARTIAL_TRAILING","EXHAUSTION","TIME_BASED","STRUCTURAL")
def select(market,frame,records,as_of,min_samples=100,min_folds=5):
    if market not in MARKETS or frame not in FRAMES or as_of.utcoffset() is None or min_samples<100 or min_folds<5:raise ValueError("Invalid scope")
    groups={};seen=set()
    for r in records:
        if r.get("market")!=market or r.get("timeframe")!=frame or r.get("side") not in ("BUY","SELL") or r.get("entry") not in ENTRIES or r.get("exit") not in EXITS:continue
        t=r["available_at"];expiry=r["expires_at"]
        if t.utcoffset() is None or expiry.utcoffset() is None or not t<=as_of<expiry:continue
        if not all(r.get(k) is True for k in ("validation_only","costs_included","purged_folds","point_in_time_verified")) or r.get("drift") is not False:continue
        if r.get("samples",0)<min_samples or r.get("folds",0)<min_folds:continue
        key=(r["side"],r["entry"],r["exit"],r["config_id"])
        if key in seen:raise ValueError("Duplicate configuration")
        seen.add(key)
        gain=r["validation_mean_net_r"];dd=r["validation_drawdown_r"];positive=r["positive_fold_fraction"]
        if not all(isfinite(x) for x in (gain,dd,positive)) or gain<=0 or dd<0 or not .6<=positive<=1:continue
        score=gain/(1+dd)*positive
        groups.setdefault((r["side"],r["entry"]),[]).append({"entry":r["entry"],"exit":r["exit"],"config_id":r["config_id"],"validation_score":score,"samples":r["samples"],"folds":r["folds"]})
    result={}
    for side in ("BUY","SELL"):
        result[side]={}
        for entry in ENTRIES:
            candidates=sorted(groups.get((side,entry),[]),key=lambda x:(-x["validation_score"],x["config_id"],x["exit"]))
            result[side][entry]={"status":"RESEARCH_CANDIDATE" if candidates else "INSUFFICIENT_EVIDENCE","selected":candidates[0] if candidates else None,"eligible_count":len(candidates),"holdout_required":True}
    return {"market":market,"timeframe":frame,"strategies":result,"signal":"WAIT","confidence":None,"promotion_allowed":False}

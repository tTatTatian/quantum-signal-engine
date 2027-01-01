"""Descriptive event study with nonoverlapping outcomes and temporal holdout."""
from datetime import datetime
from statistics import median
from macro_reactions import reaction
from strategy_engine import MARKETS,FRAMES
def study(market,frame,candles,events,split,as_of,horizon=5,min_samples=20):
    if market not in MARKETS or frame not in FRAMES or any(t.utcoffset() is None for t in (split,as_of)) or split>=as_of or min_samples<2:raise ValueError("Invalid study")
    grouped={};seen=set()
    for e in sorted(events,key=lambda x:x["observed_at"]):
        if market not in e["markets"] or frame not in e["timeframes"]:continue
        observed=datetime.fromisoformat(e["observed_at"]);event=datetime.fromisoformat(e["event_at"])
        if any(t.utcoffset() is None for t in (observed,event)) or observed>as_of:continue
        origin=max(observed,event)
        if origin>=as_of:continue
        key=(e["source"],e["event_id"])
        if key in seen:continue
        seen.add(key)
        r=reaction(candles,origin,as_of,horizon=horizon)
        if r["status"]!="OBSERVED_HISTORICAL":continue
        end=datetime.fromisoformat(r["outcome_available_at"])
        fold="TRAIN" if end<split else "HOLDOUT" if origin>=split else None
        if fold is None:continue
        bucket=grouped.setdefault((e["category"],fold),[])
        if any(origin<old_end and old_origin<end for old_origin,old_end,_ in bucket):continue
        bucket.append((origin,end,r))
    results=[]
    for (category,fold),bucket in sorted(grouped.items()):
        rows=[r for _,_,r in bucket];n=len(rows)
        results.append({"category":category,"fold":fold,"samples":n,"status":"RESEARCH_ONLY" if n>=min_samples else "INSUFFICIENT_SAMPLES","median_return_pct":median(r["final_return_pct"] for r in rows) if n>=min_samples else None,"median_excursion_pct":median(r["max_up_pct"]-r["max_down_pct"] for r in rows) if n>=min_samples else None,"reversal_fraction":sum(r["direction_reversal"] for r in rows)/n if n>=min_samples else None})
    return {"market":market,"timeframe":frame,"results":results,"causal_attribution":False,"matched_control_verified":False,"predictive_weight_authorized":False,"signal":"WAIT"}

"""Historical event outcomes; descriptive, not causal attribution."""
from datetime import datetime
from statistics import median

def reaction(candles,event_at,as_of,horizon=5,pre_bars=5):
    if any(t.utcoffset() is None for t in (event_at,as_of)) or horizon<1 or pre_bars<1:raise ValueError("Invalid window")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Overlapping candles")
    before=[c for c in rows if c.end<=event_at]
    after=[c for c in rows if c.start>=event_at][:horizon]
    if len(before)<pre_bars or len(after)<horizon:return {"status":"UNAVAILABLE"}
    base=before[-1].close
    if base<=0:return {"status":"UNAVAILABLE"}
    pct=lambda x:(x/base-1)*100
    first=pct(after[0].close);final=pct(after[-1].close)
    return {"status":"OBSERVED_HISTORICAL","event_at":event_at.isoformat(),"outcome_available_at":after[-1].end.isoformat(),"pre_return_pct":(base/before[-pre_bars].open-1)*100,"first_full_bar_return_pct":first,"final_return_pct":final,"max_up_pct":max(0,pct(max(c.high for c in after))),"max_down_pct":min(0,pct(min(c.low for c in after))),"direction_reversal":first*final<0,"horizon_bars":horizon,"event_spanning_bar_excluded":True,"causal_attribution":False}

def summarize(outcomes,as_of,min_samples=20):
    if as_of.utcoffset() is None or min_samples<2:raise ValueError("Invalid settings")
    eligible=[x for x in outcomes if x.get("status")=="OBSERVED_HISTORICAL" and datetime.fromisoformat(x["outcome_available_at"])<=as_of]
    if len(eligible)<min_samples:return {"status":"UNAVAILABLE","samples":len(eligible)}
    return {"status":"RESEARCH_ONLY","samples":len(eligible),"median_return_pct":median(x["final_return_pct"] for x in eligible),"positive_fraction":sum(x["final_return_pct"]>0 for x in eligible)/len(eligible),"reversal_fraction":sum(x["direction_reversal"] for x in eligible)/len(eligible),"confidence":None}

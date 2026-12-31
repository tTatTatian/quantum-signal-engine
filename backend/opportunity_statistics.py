"""Descriptive historical frequencies, not calibrated future probabilities."""
from datetime import datetime
from math import isfinite,sqrt
from statistics import median
def summarize(rows,market,frame,side,strategy,as_of,min_samples=30):
    if as_of.utcoffset() is None or min_samples<2:raise ValueError("Invalid settings")
    unique={}
    for r in rows:
        if (r["market"],r["timeframe"],r["side"],r["strategy"])!=(market,frame,side,strategy):continue
        end=r["outcome_available_at"]
        if end.utcoffset() is None:raise ValueError("Invalid timestamp")
        if end>as_of or r.get("complete") is not True:continue
        key=r["id"]
        if key in unique and unique[key]!=r:raise ValueError("Conflicting outcome")
        unique[key]=r
    eligible=list(unique.values());filled=[r for r in eligible if r["filled"]]
    if len(eligible)<min_samples or len(filled)<min_samples:return {"status":"UNAVAILABLE","opportunities":len(eligible),"fills":len(filled)}
    def frequency(count,n):
        p=count/n;z=1.96;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
        return {"frequency":p,"samples":n,"wilson_95":[max(0,c-h),min(1,c+h)]}
    for r in filled:
        if not all(isfinite(r[k]) for k in ("net_r","mae_r","mfe_r","bars_to_entry","bars_to_exit")) or min(r["mae_r"],r["mfe_r"],r["bars_to_entry"],r["bars_to_exit"])<0:raise ValueError("Invalid outcome")
    return {"status":"RESEARCH_ONLY","opportunities":len(eligible),"fills":len(filled),"entry_frequency":frequency(len(filled),len(eligible)),"target_frequencies":{str(i):frequency(sum(i in r["targets_hit"] for r in filled),len(filled)) for i in (1,2,3)},"stop_frequency":frequency(sum(bool(r["stopped"]) for r in filled),len(filled)),"mean_net_r":sum(r["net_r"] for r in filled)/len(filled),"median_mae_r":median(r["mae_r"] for r in filled),"median_mfe_r":median(r["mfe_r"] for r in filled),"median_bars_to_entry":median(r["bars_to_entry"] for r in filled),"median_bars_to_exit":median(r["bars_to_exit"] for r in filled),"independence_verified":False,"confidence":None}

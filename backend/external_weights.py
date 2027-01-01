"""Propose research weights from paired out-of-sample ablation evidence."""
from math import isfinite
from datetime import datetime
from strategy_engine import MARKETS,FRAMES
GROUPS=("calendar","news","geopolitics","flows","orderbook","derivatives","stablecoins","macro")
def propose(market,frame,records,as_of,min_samples=100,min_folds=5):
    if market not in MARKETS or frame not in FRAMES or as_of.utcoffset() is None or min_samples<100 or min_folds<5:raise ValueError("Invalid scope")
    latest={};excluded={}
    for r in records:
        if r.get("market")!=market or r.get("timeframe")!=frame or r.get("group") not in GROUPS:continue
        t=r["available_at"]
        if t.utcoffset() is None or t>as_of:continue
        g=r["group"]
        if g in latest and t==latest[g]["available_at"] and r!=latest[g]:raise ValueError("Conflicting evidence")
        if g not in latest or t>latest[g]["available_at"]:latest[g]=r
    scores={}
    for g in GROUPS:
        r=latest.get(g)
        if not r:excluded[g]="MISSING";continue
        expiry=r["expires_at"]
        if expiry.utcoffset() is None or expiry<=as_of:excluded[g]="STALE";continue
        if not all(r.get(k) is True for k in ("out_of_sample","paired_ablation","costs_included","point_in_time_verified")) or r.get("drift") is not False or r.get("contradiction") is not False or r.get("samples",0)<min_samples or r.get("folds",0)<min_folds:
            excluded[g]="VALIDATION_INSUFFICIENT";continue
        gain=r["net_r_improvement"];brier=r["brier_improvement"]
        if not all(isfinite(x) for x in (gain,brier)) or gain<=0 or not 0<brier<=1:excluded[g]="NO_POSITIVE_INCREMENTAL_SKILL";continue
        scores[g]=min(gain,1)*brier
    total=sum(scores.values())
    return {"market":market,"timeframe":frame,"proposed_weights":{g:v/total for g,v in scores.items()} if total else {},"excluded":excluded,"status":"RESEARCH_PROPOSAL" if scores else "INSUFFICIENT_EVIDENCE","promotion_allowed":False,"signal":"WAIT"}

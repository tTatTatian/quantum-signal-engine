"""Calibrate supplied out-of-sample predictions, not indicator scores."""
from probability_calibration import calibrate
from strategy_engine import MARKETS,FRAMES
OUTCOMES=("ENTRY","TP1","TP2","TP3","STOP","REVERSAL","EXHAUSTION")
def evaluate(market,frame,side,strategy,version,records,cutoff,as_of):
    if market not in MARKETS or frame not in FRAMES or side not in ("BUY","SELL") or not version or any(t.utcoffset() is None for t in (cutoff,as_of)) or cutoff>=as_of:raise ValueError("Invalid scope")
    reports={}
    for outcome in OUTCOMES:
        scope=dict(market=market,timeframe=frame,side=side,strategy=strategy,outcome=outcome)
        rows=[];seen=set()
        for r in records:
            if r.get("scope")!=scope or r.get("version")!=version or r.get("out_of_sample") is not True or r.get("point_in_time_verified") is not True:continue
            origin=r["origin"];predicted=r["predicted_at"];trained=r["training_cutoff"]
            if any(t.utcoffset() is None for t in (origin,predicted,trained)) or not trained<predicted<=origin:continue
            if outcome in ("TP1","TP2","TP3","STOP") and r.get("conditional_on_fill") is not True:continue
            if outcome in ("REVERSAL","EXHAUSTION") and not r.get("label_definition_version"):continue
            if origin in seen:raise ValueError("Duplicate prediction origin")
            seen.add(origin);rows.append(r)
        report=calibrate(rows,scope,cutoff,as_of)
        eligible=report["covered_samples"]>=100 and report["coverage"]>=.8 and report["calibrated_brier"] is not None and report["calibrated_brier"]<report["raw_brier"]
        reports[outcome]={**report,"version":version,"research_eligible":eligible,"conditional_on_fill":outcome in ("TP1","TP2","TP3","STOP"),"probability":None}
    return {"market":market,"timeframe":frame,"side":side,"strategy":strategy,"version":version,"reports":reports,"promotion_allowed":False,"signal":"WAIT","provenance_independently_verified":False}

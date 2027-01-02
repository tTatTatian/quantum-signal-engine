"""Bounded integrated research pipeline; no operational authorization."""
from datetime import datetime
from confirmed_backtest import replay
from adaptive_exit_replay import compare
from exit_walk_forward import optimize
from strategy_engine import research_plans
from parameter_stability import assess
def run(market,frame,candles,as_of,stride=5,max_origins=100):
    rows=[c for c in candles if c.end<=as_of]
    confirmed=replay(market,frame,rows,as_of,stride=stride,max_origins=max_origins)
    indices={c.start:i for i,c in enumerate(rows)}
    prefixes={c.end:i+1 for i,c in enumerate(rows)}
    records=[];skipped=0
    for o in confirmed["outcomes"]:
        if not o.get("filled") or not o.get("complete") or o.get("exit_policy")!="PARTIAL_TRAILING":continue
        origin=o["origin"];idx=indices.get(o["confirmed_at"])
        if idx is None:continue
        plans=research_plans(market,frame,rows[:prefixes[origin]],origin)["plans"]
        p=next((p for p in plans if p["side"]==o["side"] and p["type"]==o["entry_strategy"]),None)
        if p is None:continue
        comparison=compare(rows[:idx+21],idx,o["side"],p["stop"],p["exit_targets"][-1],as_of)
        outcomes=comparison["results"]
        if len(outcomes)!=4 or not all(x["complete"] for x in outcomes):skipped+=1;continue
        outcomes=outcomes+[{"policy":"PARTIAL_TRAILING","net_r":o["realized_net_r"],"outcome_available_at":o["outcome_available_at"]}]
        for x in outcomes:
            records.append({"market":market,"timeframe":frame,"side":o["side"],"entry_strategy":o["entry_strategy"],"origin":origin,"complete":True,"filled":True,"policy":x["policy"],"net_r":x["net_r"],"outcome_available_at":x["outcome_available_at"]})
    reports=[]
    for side,kind in sorted({(r["side"],r["entry_strategy"]) for r in records}):
        report=optimize(market,frame,side,kind,records,as_of)
        report['stability']=assess(report['folds'])
        reports.append(report)
    return {"market":market,"timeframe":frame,"confirmed_outcomes":len(confirmed["outcomes"]),"paired_records":len(records),"skipped_incomplete":skipped,"reports":reports,"calibration_completed":False,"stability_completed":bool(reports) and all(r["stability"]["status"]=="RESEARCH_ONLY" for r in reports),"promotion_allowed":False,"signal":"WAIT"}

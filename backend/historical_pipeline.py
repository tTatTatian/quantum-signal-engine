"""Baseline technical replay; external fusion and adaptive exits not yet wired."""
from strategy_engine import research_plans
from strategy_simulation import simulate
from opportunity_statistics import summarize
def replay(market,frame,candles,as_of,warmup=60,stride=1,max_hold=20,cost_bps=10):
    if as_of.utcoffset() is None or warmup<15 or stride<1:raise ValueError("Invalid replay settings")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    outcomes=[];pending=0
    for i in range(warmup,len(rows),stride):
        origin=rows[i-1].end
        snapshot=research_plans(market,frame,rows[:i],origin)
        for plan in snapshot.get("plans",[]):
            result=simulate(plan,rows[i:],origin,as_of,max_hold=max_hold,cost_bps=cost_bps)
            if not result["complete"]:
                pending+=1;continue
            outcomes.append({**result,"id":f"{market}|{frame}|{origin.isoformat()}|{plan['side']}|{plan['type']}","market":market,"timeframe":frame,"side":plan["side"],"strategy":plan["type"]})
    groups=sorted({(r["side"],r["strategy"]) for r in outcomes})
    stats=[{"side":side,"strategy":kind,**summarize(outcomes,market,frame,side,kind,as_of)} for side,kind in groups]
    return {"status":"RESEARCH_ONLY","market":market,"timeframe":frame,"outcomes":outcomes,"pending":pending,"statistics":stats,"mode":"TECHNICAL_ZONE_TOUCH_BASELINE","external_fusion":False,"adaptive_exits":False,"overlapping_opportunities":True,"confidence":None}

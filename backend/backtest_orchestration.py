"""Bounded zone-touch baseline; not confirmation-aware or portfolio returns."""
from math import isfinite
from strategy_engine import research_plans,MARKETS,FRAMES
from strategy_simulation import simulate
def run(market,frame,candles,as_of,split,warmup=60,stride=5,max_origins=500):
    if market not in MARKETS or frame not in FRAMES or any(t.utcoffset() is None for t in (as_of,split)) or split>=as_of or warmup<60 or stride<1 or not 1<=max_origins<=500:raise ValueError("Invalid settings")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    origins=list(range(warmup,len(rows),stride))
    if len(origins)>max_origins:raise ValueError("Origin budget exceeded")
    groups={}
    for i in origins:
        origin=rows[i-1].end
        plans=research_plans(market,frame,rows[:i],origin)["plans"]
        for p in plans:
            for hold,cost in ((10,10),(20,10),(20,20)):
                outcome=simulate(p,rows[i:i+hold+10],origin,as_of,max_hold=hold,cost_bps=cost)
                if not outcome["complete"]:continue
                end=outcome["outcome_available_at"]
                partition="VALIDATION" if end<split else "HOLDOUT" if origin>=split else None
                if partition is None:continue
                key=(p["side"],p["type"],hold,cost,partition)
                g=groups.setdefault(key,[])
                if g and origin<g[-1][0]:continue
                g.append((end,outcome))
    results=[]
    for (side,entry,hold,cost,partition),g in sorted(groups.items()):
        filled=[o["net_r"] for _,o in g if o["filled"]]
        equity=peak=dd=0.
        for v in filled:
            equity+=v;peak=max(peak,equity);dd=max(dd,peak-equity)
        results.append(dict(side=side,entry=entry,exit="FIXED_TARGETS",max_hold=hold,cost_bps=cost,partition=partition,opportunities=len(g),fills=len(filled),mean_net_r=sum(filled)/len(filled) if filled else None,drawdown_r=dd,positive_fraction=sum(v>0 for v in filled)/len(filled) if filled else None))
    return {"market":market,"timeframe":frame,"results":results,"mode":"ZONE_TOUCH_BASELINE","confirmation_integrated":False,"walk_forward_completed":False,"promotion_allowed":False,"signal":"WAIT"}

"""Bounded offline replay of technical zone-touch baseline, not confirmed entries."""
from ml_external_features import extract
from ml_labels import labels
from ml_dataset_builder import build
from strategy_engine import research_plans,CONFIGS
from strategy_simulation import simulate
def replay(market,frame,candles,records,as_of,features,warmup=60,stride=1,max_hold=20,max_origins=500):
    if (market,frame) not in CONFIGS or as_of.utcoffset() is None or warmup<35 or stride<1 or not 1<=max_origins<=2000:raise ValueError("Invalid replay settings")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    indices=range(warmup,len(rows),stride)
    if len(indices)>max_origins:raise ValueError("Replay budget exceeded")
    snapshots=[];outcomes=[];pending=0
    for i in indices:
        origin=rows[i-1].end
        s=extract(market,frame,rows[:i],records,origin)
        snapshots.append({**s,"origin":origin})
        for plan in research_plans(market,frame,rows[:i],origin)["plans"]:
            result=simulate(plan,rows[i:],origin,as_of,max_hold=max_hold)
            if not result["complete"]:pending+=1;continue
            outcomes.extend(labels(market,frame,plan["side"],plan["type"],origin,result,as_of))
    scopes={tuple(sorted(l["scope"].items())) for l in outcomes}
    datasets=[build(snapshots,outcomes,dict(s),features,as_of) for s in sorted(scopes)]
    return {"status":"RESEARCH_ONLY","mode":"TECHNICAL_ZONE_TOUCH_BASELINE","snapshots":len(snapshots),"labels":len(outcomes),"pending":pending,"datasets":datasets,"training_authorized":False,"confirmation_integrated":False,"overlapping_opportunities":True}

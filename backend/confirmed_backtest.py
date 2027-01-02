"""Confirmed entries at next candle open; conservative entry-bar stop handling."""
from datetime import datetime
from strategy_confirmation import evaluate_plan
from partial_exit_simulation import manage
from strategy_engine import research_plans
def replay_plan(plan,candles,origin,as_of,max_hold=20):
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    result=evaluate_plan(plan,rows,origin,as_of)
    if result["status"]!="RESEARCH_CONFIRMED":return {"status":result["status"],"filled":False,"complete":result["status"] in ("INVALIDATED","EXPIRED")}
    confirmed=datetime.fromisoformat(result["confirmed_at"])
    idx=next((i for i,c in enumerate(rows) if c.start>=confirmed),None)
    if idx is None:return {"status":"PENDING","filled":False,"complete":False}
    c=rows[idx];entry=c.open;stop=plan["stop"];targets=plan["exit_targets"];side=plan["side"];sign=1 if side=="BUY" else -1
    if c.start!=confirmed:return {"status":"CANDLE_GAP","filled":False,"complete":False}
    if c.start>=datetime.fromisoformat(plan["expires_at"]) or sign*(entry-stop)<=0 or any(sign*(v-entry)<=0 for v in targets):return {"status":"ENTRY_INVALIDATED","filled":False,"complete":True,"outcome_available_at":c.end}
    risk=sign*(entry-stop)
    if (c.low<=stop if sign==1 else c.high>=stop):
        return {"status":"RESEARCH_ONLY","filled":True,"complete":True,"realized_net_r":(-risk-.0009*(entry+stop))/risk,"outcome_available_at":c.end,"confirmed_at":confirmed,"entry":entry,"exit_policy":"ENTRY_BAR_STOP_FIRST"}
    out=manage(rows,idx,side,entry,stop,targets,as_of,max_bars=max_hold)
    return {**out,"filled":True,"confirmed_at":confirmed,"entry":entry,"outcome_available_at":datetime.fromisoformat(out["events"][-1]["at"]) if out.get("complete") and out.get("events") else None,"exit_policy":"PARTIAL_TRAILING","entry_bar_profit_ignored":True}
def replay(market,frame,candles,as_of,warmup=60,stride=5,max_origins=100):
    if warmup<60 or stride<1 or not 1<=max_origins<=100:raise ValueError("Invalid budget")
    rows=[c for c in candles if c.end<=as_of];indices=list(range(warmup,len(rows),stride))
    if len(indices)>max_origins:raise ValueError("Origin budget exceeded")
    outcomes=[]
    for i in indices:
        origin=rows[i-1].end
        for p in research_plans(market,frame,rows[:i],origin)["plans"]:
            out=replay_plan(p,rows[:i+40],origin,as_of)
            outcomes.append({"market":market,"timeframe":frame,"side":p["side"],"entry_strategy":p["type"],"origin":origin,**out})
    return {"outcomes":outcomes,"promotion_allowed":False,"signal":"WAIT"}

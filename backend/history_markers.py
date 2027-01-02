"""Historical simulated events, never actual trades."""
from confirmed_backtest import replay
def markers(market,frame,candles,as_of):
    rows=[c for c in candles if c.end<=as_of][-300:]
    result=replay(market,frame,rows,as_of,warmup=60,stride=20,max_origins=12)
    events=[]
    for o in result["outcomes"]:
        if not o.get("filled"):continue
        side=o["side"];strategy=o["entry_strategy"]
        origin=o["origin"].isoformat()
        confirmed=o["confirmed_at"]
        c=next((c for c in rows if c.start==confirmed),None)
        if c is None:continue
        events.append(dict(timestamp=confirmed.isoformat(),price=o["entry"],side=side,event="SIMULATED_ENTRY",strategy=strategy,origin=origin))
        if o.get("exit_policy")=="ENTRY_BAR_STOP_FIRST":
            events.append(dict(timestamp=c.end.isoformat(),price=None,side=side,event="ENTRY_BAR_STOP",strategy=strategy,origin=origin))
        for e in o.get("events",[]):
            events.append(dict(timestamp=e["at"],price=e["price"],side=side,event=e["reason"],strategy=strategy,origin=origin))
    return dict(status="RESEARCH_ONLY",markers=events,origin_stride=20,window_candles=len(rows),signal="WAIT",promotion_allowed=False)

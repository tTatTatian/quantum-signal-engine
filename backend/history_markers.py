"""Historical simulated events, never actual trades."""
from confirmed_backtest import replay
from math import isfinite,sqrt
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
    return dict(status="RESEARCH_ONLY",statistics=statistics(result["outcomes"]),markers=events,origin_stride=20,window_candles=len(rows),signal="WAIT",promotion_allowed=False)

def statistics(outcomes):
    groups={}
    for o in outcomes:groups.setdefault((o["side"],o["entry_strategy"]),[]).append(o)
    result=[]
    for (side,strategy),rows in sorted(groups.items()):
        filled=[o for o in rows if o.get("filled")]
        done=[o for o in filled if o.get("complete") and isinstance(o.get("realized_net_r"),(int,float)) and isfinite(o["realized_net_r"])]
        n=len(done)
        rate=lambda count:count/n if n else None
        net=[o["realized_net_r"] for o in done]
        def hit(o,k):return any(e.get("reason")==k for e in o.get("events",[]))
        result.append(dict(side=side,strategy=strategy,attempts=len(rows),fills=len(filled),completed=n,win_rate=rate(sum(v>0 for v in net)),mean_net_r=sum(net)/n if n else None,target_rates={k:rate(sum(hit(o,k) for o in done)) for k in ("TP1","TP2","TP3")},stop_rate=rate(sum(hit(o,"STOP") or o.get("exit_policy")=="ENTRY_BAR_STOP_FIRST" for o in done)),nonoverlap=nonoverlap_metrics(filled),maximum_drawdown=None,out_of_sample_verified=False,overlapping_trades_possible=True))
    return result

def nonoverlap_metrics(filled):
    # Earliest entry wins; unresolved positions block later entries.
    ordered=sorted((o for o in filled if o.get("confirmed_at") is not None),key=lambda o:(o["confirmed_at"],o["origin"]))
    net=[];until=None;unresolved=False;skipped=0
    for o in ordered:
        if unresolved or (until is not None and o["confirmed_at"]<until):
            skipped+=1;continue
        end=o.get("outcome_available_at");v=o.get("realized_net_r")
        if not o.get("complete") or end is None or end<=o["confirmed_at"] or not isinstance(v,(int,float)) or not isfinite(v):
            unresolved=True;continue
        until=end;net.append(v)
    n=len(net);equity=peak=drawdown=0.;curve=[]
    for v in net:
        equity+=v;peak=max(peak,equity);drawdown=max(drawdown,peak-equity);curve.append(equity)
    wins=sum(v>0 for v in net);loss=-sum(v for v in net if v<0)
    interval=None
    if n:
        p=wins/n;z=1.96;d=1+z*z/n;center=(p+z*z/(2*n))/d;half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
        interval=[max(0,center-half),min(1,center+half)]
    return dict(completed=n,skipped=skipped,unresolved=unresolved,cumulative_net_r=equity if n else None,maximum_realized_drawdown_r=drawdown if n else None,profit_factor=sum(v for v in net if v>0)/loss if loss else None,mean_net_r=equity/n if n else None,win_rate=wins/n if n else None,nominal_wilson95=interval,equity_curve_r=curve,independence_verified=False,out_of_sample_verified=False)

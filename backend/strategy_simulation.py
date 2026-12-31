"""Single hypothetical position, full exit at final target; no same-bar profit assumption."""
from datetime import datetime
from math import isfinite
def simulate(plan,candles,created_at,as_of,max_hold=20,cost_bps=10):
    if any(t.utcoffset() is None for t in (created_at,as_of)) or created_at>as_of or max_hold<1 or not isfinite(cost_bps) or cost_bps<0:raise ValueError("Invalid settings")
    expiry=datetime.fromisoformat(plan["expires_at"])
    side=plan["side"];lo,hi=plan["entry_zone"];stop=plan["stop"];targets=plan["exit_targets"]
    if side not in ("BUY","SELL") or not targets or not all(isfinite(v) and v>0 for v in (lo,hi,stop,*targets)) or lo>hi or expiry.utcoffset() is None:raise ValueError("Invalid plan")
    sign=1 if side=="BUY" else -1
    entry=hi if sign==1 else lo
    risk=sign*(entry-stop)
    if risk<=0 or (sign==1 and stop>=lo) or (sign==-1 and stop<=hi) or any(sign*(v-entry)<=0 for v in targets) or any(sign*(b-a)<=0 for a,b in zip(targets,targets[1:])):raise ValueError("Invalid geometry")
    rows=[c for c in candles if c.start>=created_at and c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    filled=False;hits=[];mae=mfe=0.;held=0;bars_to_entry=0
    def finish(c,price,stopped):
        return {"complete":True,"filled":True,"outcome_available_at":c.end,"net_r":(sign*(price-entry)-entry*cost_bps/10000)/risk,"mae_r":mae,"mfe_r":mfe,"bars_to_entry":bars_to_entry,"bars_to_exit":held,"targets_hit":hits,"stopped":stopped,"exit_price":price,"intrabar_policy":"STOP_FIRST","excursions_are_bar_bounds":True}
    for i,c in enumerate(rows):
        if not filled:
            if c.end>expiry:break
            if not c.low<=entry<=c.high:continue
            filled=True;bars_to_entry=i+1
            # Entry candle may have touched stop after entry; assume adverse order.
            if (c.low<=stop if sign==1 else c.high>=stop):
                mae=max(0,sign*(entry-(c.low if sign==1 else c.high))/risk)
                return finish(c,stop,True)
            continue
        held+=1
        mae=max(mae,sign*(entry-(c.low if sign==1 else c.high))/risk)
        mfe=max(mfe,sign*((c.high if sign==1 else c.low)-entry)/risk)
        if (c.low<=stop if sign==1 else c.high>=stop):return finish(c,min(stop,c.open) if sign==1 else max(stop,c.open),True)
        for j,v in enumerate(targets,1):
            if j not in hits and (c.high>=v if sign==1 else c.low<=v):hits.append(j)
        if len(hits)==len(targets):return finish(c,targets[-1],False)
        if held>=max_hold:return finish(c,c.close,False)
    if not filled and rows and rows[-1].end>=expiry:return {"complete":True,"filled":False,"outcome_available_at":rows[-1].end}
    return {"complete":False,"filled":filled,"status":"PENDING_OR_INSUFFICIENT_DATA"}

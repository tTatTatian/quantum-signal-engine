"""Hypothetical already-filled position; conservative stop-first OHLC execution."""
from math import isfinite
from indicators import atr
def manage(candles,entry_index,side,entry,stop,targets,as_of,fractions=(.33,.33,.34),max_bars=20,trail_atr=2,fee_bps=5,spread_bps=4,slippage_bps=2):
    if as_of.utcoffset() is None or side not in ("BUY","SELL") or not 0<=entry_index<len(candles) or max_bars<1:raise ValueError("Invalid context")
    if len(targets)!=len(fractions) or not targets or abs(sum(fractions)-1)>1e-9 or any(f<=0 for f in fractions):raise ValueError("Invalid allocations")
    if not all(isfinite(x) for x in (entry,stop,*targets,*fractions,trail_atr,fee_bps,spread_bps,slippage_bps)) or min(entry,stop,*targets,trail_atr)<=0 or min(fee_bps,spread_bps,slippage_bps)<0:raise ValueError("Invalid prices or costs")
    sign=1 if side=="BUY" else -1;risk=sign*(entry-stop)
    if risk<=0 or any(sign*(v-entry)<=0 for v in targets) or any(sign*(b-a)<=0 for a,b in zip(targets,targets[1:])):raise ValueError("Invalid geometry")
    rows=[c for c in candles if c.end<=as_of]
    if entry_index>=len(rows):return {"status":"UNAVAILABLE"}
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    volatility=atr(rows);remaining=1.;events=[];net=0.;next_target=0;active_stop=stop
    cost=(fee_bps+spread_bps/2+slippage_bps)/10000
    def close(c,price,fraction,reason):
        nonlocal remaining,net
        net+=fraction*(sign*(price-entry)-cost*(entry+price))/risk
        remaining=max(0,remaining-fraction)
        events.append({"at":c.end.isoformat(),"price":price,"fraction":fraction,"reason":reason})
    for i in range(entry_index+1,min(len(rows),entry_index+max_bars+1)):
        c=rows[i]
        if rows[i-1].end!=c.start:return {"status":"UNAVAILABLE","reason":"CANDLE_GAP"}
        if (c.low<=active_stop if sign==1 else c.high>=active_stop):
            close(c,min(active_stop,c.open) if sign==1 else max(active_stop,c.open),remaining,"STOP");break
        while next_target<len(targets) and (c.high>=targets[next_target] if sign==1 else c.low<=targets[next_target]):
            close(c,targets[next_target],min(remaining,fractions[next_target]),"TP"+str(next_target+1));next_target+=1
        if remaining<1e-9:break
        if i-entry_index>=max_bars:close(c,c.close,remaining,"TIME_EXIT");break
        if next_target:
            candidate=entry
            if volatility[i] is not None:candidate=max(entry,c.close-trail_atr*volatility[i]) if sign==1 else min(entry,c.close+trail_atr*volatility[i])
            active_stop=max(active_stop,candidate) if sign==1 else min(active_stop,candidate)
    return {"status":"RESEARCH_ONLY","complete":remaining<1e-9,"remaining":remaining,"realized_net_r":net,"events":events,"next_stop":active_stop,"confidence":None}

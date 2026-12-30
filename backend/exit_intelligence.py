"""Causal research exit simulation; conservative same-bar ambiguity."""
from indicators import atr,rsi
from oscillators import stochastic_engine,stoch_rsi_engine
from market_structure import structure

def evaluate_exit(candles,entry_index,side,entry,stop,targets,max_bars=20,trail_atr=2):
    if side not in ("BUY","SELL") or not 0<=entry_index<len(candles) or max_bars<1 or trail_atr<=0:raise ValueError("Invalid configuration")
    d=1 if side=="BUY" else -1
    if entry<=0 or stop<=0 or d*(entry-stop)<=0 or not targets or any(t<=0 or d*(t-entry)<=0 for t in targets):raise ValueError("Invalid levels")
    if any(d*(b-a)<=0 for a,b in zip(targets,targets[1:])):raise ValueError("Unordered targets")
    a=atr(candles);r=rsi([c.close for c in candles]);k,sd,_=stochastic_engine(candles);sk,ssd,_=stoch_rsi_engine([c.close for c in candles]);s=structure(candles)
    active=stop;peak=entry;mae=mfe=0;hits=[];events=[]
    for i in range(entry_index+1,len(candles)):
        c=candles[i];f=c.high if d==1 else c.low;bad=c.low if d==1 else c.high
        mae=max(mae,-d*(bad-entry));mfe=max(mfe,d*(f-entry))
        if d*(bad-active)<=0:
            fill=min(active,c.open) if d==1 else max(active,c.open)
            events.append({"index":i,"type":"STOP","price":fill,"intrabar_order":"STOP_FIRST"});break
        for j,t in enumerate(targets):
            if j not in hits and d*(f-t)>=0:
                hits.append(j);events.append({"index":i,"type":"TARGET","target":j+1,"price":t})
        if len(hits)==len(targets):break
        reversal=s[i]["event"]==("CHOCH_DOWN" if d==1 else "CHOCH_UP")
        exhaustion=all(v is not None for v in (r[i],r[i-1],k[i],sd[i],sk[i],ssd[i])) and d*(r[i]-r[i-1])<0 and d*(k[i]-sd[i])<0 and d*(sk[i]-ssd[i])<0 and (r[i-1]>=70 if d==1 else r[i-1]<=30)
        if reversal or exhaustion or i-entry_index>=max_bars:
            events.append({"index":i,"type":"STRUCTURE_EXIT" if reversal else "EXHAUSTION_EXIT" if exhaustion else "TIME_EXIT","price":c.close});break
        peak=max(peak,f) if d==1 else min(peak,f)
        candidate=peak-d*trail_atr*a[i] if a[i] is not None else active
        if hits:candidate=max(candidate,entry) if d==1 else min(candidate,entry)
        active=max(active,candidate) if d==1 else min(active,candidate)
    return {"events":events,"next_stop":active,"mae_bar_bound":mae,"mfe_bar_bound":mfe,"status":"RESEARCH_ONLY","costs_included":False}

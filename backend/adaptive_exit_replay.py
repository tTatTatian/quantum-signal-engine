"""Compare full-position exit policies on identical hypothetical entries."""
from math import isfinite
from confluence import confluence
from market_structure import structure
from adaptive_exit import assess_exit
from datetime import timedelta
def compare(candles,entry_index,side,stop,target,as_of,external=(),max_hold=20,cost_bps=18):
    rows=[c for c in candles if c.end<=as_of]
    if side not in ("BUY","SELL") or as_of.utcoffset() is None or not 0<=entry_index<len(rows) or max_hold<1 or not isfinite(cost_bps) or cost_bps<0:raise ValueError("Invalid context")
    if any(a.end!=b.start for a,b in zip(rows[entry_index:],rows[entry_index+1:])):return {"status":"CANDLE_GAP","results":[]}
    entry=rows[entry_index].open;sign=1 if side=="BUY" else -1;risk=sign*(entry-stop)
    if not all(isfinite(x) and x>0 for x in (entry,stop,target)) or risk<=0 or sign*(target-entry)<=0:raise ValueError("Invalid geometry")
    results=[]
    for policy in ("FIXED_TARGETS","EXHAUSTION","STRUCTURAL","ADAPTIVE"):
        pending=None;out=None
        for i in range(entry_index,min(len(rows),entry_index+max_hold+1)):
            c=rows[i];price=None;reason=None
            if pending:price=c.open;reason=pending
            elif (c.low<=stop if sign==1 else c.high>=stop):price=min(stop,c.open) if sign==1 else max(stop,c.open);reason="STOP"
            elif i>entry_index and (c.high>=target if sign==1 else c.low<=target):price=target;reason="TARGET"
            elif i-entry_index>=max_hold:price=c.close;reason="TIME_EXIT"
            if price is not None:
                out={"policy":policy,"complete":True,"reason":reason,"exit_price":price,"outcome_available_at":c.end,"net_r":(sign*(price-entry)-cost_bps/20000*(entry+price))/risk};break
            if policy=="FIXED_TARGETS":continue
            prefix=rows[:i+1];s=confluence(prefix)[-1];st=structure(prefix)[-1]
            adverse_structure=st.get("event")==("CHOCH_DOWN" if sign==1 else "CHOCH_UP")
            exhaustion=s is not None and sign*s["reversal"]<=-2/3
            if policy=="EXHAUSTION" and exhaustion:pending="EXHAUSTION"
            if policy=="STRUCTURAL" and adverse_structure:pending="STRUCTURAL"
            if policy=="ADAPTIVE":
                ev={}
                for group,score in (("momentum",s["reversal"] if s else None),("structure",-sign if adverse_structure else 0)):
                    if score is not None:ev[group]={"score":score,"observed_at":c.end,"expires_at":c.end+timedelta(seconds=1),"verified":True}
                for group in ("pivot","liquidity","external"):
                    eligible=[r for r in external if r.get("group")==group and r["observed_at"]<=c.end<r["expires_at"] and r.get("verified") is True]
                    if eligible:ev[group]=max(eligible,key=lambda r:r["observed_at"])
                if assess_exit(side,ev,c.end)["action"]=="EXIT_CANDIDATE":pending="ADAPTIVE"
        results.append(out or {"policy":policy,"complete":False})
    return {"status":"RESEARCH_ONLY","results":results,"promotion_allowed":False,"signal":"WAIT"}

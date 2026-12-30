"""Frozen structural zones, research only. Scores are evidence, not probabilities."""
from indicators import atr,rsi
from market_structure import confirmed_pivots

def smart_pivot_events(candles,left=3,right=3,lookback=120):
    if lookback<left+right+1:raise ValueError("Invalid lookback")
    ranges=atr(candles);osc=rsi([c.close for c in candles])
    events={}
    for p in confirmed_pivots(candles,left,right):events.setdefault(p["confirmed_index"],[]).append(p)
    active={"BUY":None,"SELL":None};history=[];out=[]
    for i,c in enumerate(candles):
        for side,z in active.items():
            if z is None:continue
            if (side=="BUY" and c.close<z["invalidation"]) or (side=="SELL" and c.close>z["invalidation"]):
                out.append({"event":"INVALIDATED","index":i,"zone":dict(z)});active[side]=None
        for p in events.get(i,[]):
            j=p["pivot_index"];a=ranges[j]
            if a is None or a<=0:continue
            side="BUY" if p["kind"]=="LOW" else "SELL";d=1 if side=="BUY" else -1
            price=p["price"]
            peers=[q for q in history if q["kind"]==p["kind"] and j-lookback<=q["pivot_index"]<j and abs(q["price"]-price)<=.5*a]
            v=osc[j];extreme=v is not None and (v<=35 if d==1 else v>=65)
            rejection=d*(c.close-price)/a
            score=min(3,len(peers))+int(extreme)+min(2,max(0,rejection))
            history.append(p)
            if score<2:continue
            z={"side":side,"pivot_index":j,"confirmed_index":i,"low":price-.25*a,"high":price+.25*a,"invalidation":price-d*a,"evidence_score":score,"confidence":None,"status":"RESEARCH_ONLY"}
            if min(z["low"],z["invalidation"])<=0:continue
            old=active[side]
            if old is not None:
                if score<old["evidence_score"]+1 or abs(price-(old["low"]+old["high"])/2)<.5*a:continue
                out.append({"event":"SUPERSEDED","index":i,"zone":dict(old)})
            active[side]=z;out.append({"event":"CREATED","index":i,"zone":dict(z)})
    return out

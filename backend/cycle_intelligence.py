"""Causal research heuristics, not verified Wyckoff or Elliott labels."""
from market_structure import confirmed_pivots,structure
from math import isfinite

def cycle_phases(candles,window=20,compression=.08):
    if window<3 or compression<=0:raise ValueError("Invalid settings")
    out=[];prior=0
    for i,c in enumerate(candles):
        if i<window:out.append(None);continue
        w=candles[i-window:i];lo=min(x.low for x in w);hi=max(x.high for x in w)
        if c.close>hi:phase="BULLISH_EXPANSION";prior=1
        elif c.close<lo:phase="BEARISH_EXPANSION";prior=-1
        elif (hi-lo)/c.close<=compression:
            phase="ACCUMULATION_CANDIDATE" if prior<0 else "DISTRIBUTION_CANDIDATE" if prior>0 else "RANGE"
        else:phase="TRANSITION"
        out.append({"phase":phase,"spring":c.low<lo<c.close<=hi,"upthrust":lo<=c.close<hi<c.high,"range_low":lo,"range_high":hi,"status":"RESEARCH_ONLY"})
    return out

def volume_divergence(candles,volume_kind="unknown",left=3,right=3):
    if volume_kind!="traded":return []
    previous={};out=[]
    for p in confirmed_pivots(candles,left,right):
        i=p["pivot_index"];v=candles[i].volume
        if v is None or not isfinite(v) or v<=0:continue
        kind=p["kind"];old=previous.get(kind);previous[kind]=(p["price"],v)
        if old is None:continue
        price,vol=old
        if v<vol and ((kind=="HIGH" and p["price"]>price) or (kind=="LOW" and p["price"]<price)):
            out.append({**p,"signal":"BEARISH_VOLUME_DIVERGENCE" if kind=="HIGH" else "BULLISH_VOLUME_DIVERGENCE"})
    return out

def wave_candidates(candles,left=3,right=3):
    swings=[];out=[]
    for p in confirmed_pivots(candles,left,right):
        if swings and swings[-1]["kind"]==p["kind"]:
            old=swings[-1]
            if (p["price"]>old["price"])==(p["kind"]=="HIGH"):swings[-1]=p
            continue
        swings.append(p)
        if len(swings)<6:continue
        w=swings[-6:];a=[x["price"] for x in w];d=1 if w[0]["kind"]=="LOW" else -1
        x=[d*v for v in a]
        if x[1]>x[0] and x[0]<x[2]<x[1] and x[3]>x[1] and x[1]<x[4]<x[3] and x[5]>x[3] and x[3]-x[2]>=min(x[1]-x[0],x[5]-x[4]):
            out.append({"confirmed_index":p["confirmed_index"],"direction":"BULLISH" if d==1 else "BEARISH","pivot_indices":[z["pivot_index"] for z in w],"status":"EXPERIMENTAL_IMPULSE_CANDIDATE"})
    return out

def regime_weights(regime):
    return {"TRENDING":{"trend":.65,"momentum":.35,"reversal":0},"RANGING":{"trend":.15,"momentum":.25,"reversal":.60},"TRANSITION":{"trend":.34,"momentum":.33,"reversal":.33}}.get(regime)

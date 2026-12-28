"""Unvalidated research levels, not executable orders or predicted extrema."""
from indicators import atr
from market_structure import confirmed_pivots

def entry_zones(candles,left=3,right=3):
    if len(candles)<max(14,left+right+1):return {"status":"UNAVAILABLE"}
    a=atr(candles)[-1]
    if a is None or a<=0:return {"status":"UNAVAILABLE"}
    pivots=confirmed_pivots(candles,left,right)
    lows=[p["price"] for p in pivots if p["kind"]=="LOW"]
    highs=[p["price"] for p in pivots if p["kind"]=="HIGH"]
    price=candles[-1].close
    support=max((p for p in lows if p<price),default=None)
    resistance=min((p for p in highs if p>price),default=None)
    def plan(side,kind,level):
        if level is None:return None
        d=1 if side=="BUY" else -1
        stop=level-d*a
        targets=[level+d*a*k for k in (1.5,2,3)]
        if min(stop,*targets,level-a*.15)<=0:return None
        return {"side":side,"type":kind,"entry_zone":[level-a*.15,level+a*.15],"reference_entry":level,"invalidation":stop,"exit_targets":targets,"confirmation_required":True,"confidence":None}
    return {"status":"RESEARCH_ONLY","observed_last_closed_low":candles[-1].low,"observed_last_closed_high":candles[-1].high,"buy_pivot":plan("BUY","PIVOT",support),"sell_pivot":plan("SELL","PIVOT",resistance),"buy_momentum":plan("BUY","MOMENTUM",resistance),"sell_momentum":plan("SELL","MOMENTUM",support)}

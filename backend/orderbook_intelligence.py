"""Observable market microstructure; no inferred liquidation or trader intent."""
from math import isfinite

def book_metrics(bids,asks,band_bps=100):
    if not 0<band_bps<=1000:raise ValueError("Invalid depth band")
    if not bids or not asks:return {"status":"UNAVAILABLE"}
    for side in (bids,asks):
        if any(not isfinite(p) or not isfinite(q) or p<=0 or q<=0 for p,q in side):raise ValueError("Invalid level")
        if len({p for p,q in side})!=len(side):raise ValueError("Duplicate level")
    bid=max(p for p,q in bids);ask=min(p for p,q in asks)
    if bid>=ask:return {"status":"UNAVAILABLE","reason":"CROSSED_OR_LOCKED"}
    mid=(bid+ask)/2;band=band_bps/10000
    b=[p*q for p,q in bids if p>=mid*(1-band)]
    a=[p*q for p,q in asks if p<=mid*(1+band)]
    bd=sum(b);ad=sum(a)
    return {"status":"RESEARCH_ONLY","mid":mid,"spread_bps":(ask-bid)/mid*10000,"band_bps":band_bps,"bid_depth_quote":bd,"ask_depth_quote":ad,"imbalance":(bd-ad)/(bd+ad) if bd+ad else None,"largest_bid_share":max(b)/bd if bd else None,"largest_ask_share":max(a)/ad if ad else None,"coverage_verified":False,"direction":None}

def derivatives_context(previous_oi,current_oi,previous_price,current_price,funding_rate):
    values=(previous_oi,current_oi,previous_price,current_price,funding_rate)
    if not all(isfinite(x) for x in values) or min(previous_oi,previous_price,current_price)<=0 or current_oi<0:raise ValueError("Invalid derivatives data")
    oi=current_oi/previous_oi-1;price=current_price/previous_price-1
    return {"status":"RESEARCH_ONLY","oi_change":oi,"price_change":price,"funding_rate":funding_rate,"long_crowding_candidate":funding_rate>0 and oi>0,"short_crowding_candidate":funding_rate<0 and oi>0,"deleveraging_candidate":oi<0,"liquidations_verified":False,"direction":None,"confidence":None}

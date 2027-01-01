"""Closed-bar feature extraction with explicit missingness."""
from indicators import rsi,stochastic,stoch_rsi,atr,ema,macd,bollinger
from smart_pivots import smart_pivot_events
def snapshot(candles,as_of):
    if as_of.utcoffset() is None:raise ValueError("Invalid timestamp")
    rows=[c for c in candles if c.end<=as_of]
    if not rows:return {"status":"UNAVAILABLE","features":{}}
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    close=[c.close for c in rows];p=close[-1];a=atr(rows)[-1]
    e=ema(close,20)[-1];hist=macd(close)[2][-1];band=bollinger(close)[-1]
    f={"rsi":rsi(close)[-1],"stochastic":stochastic([c.high for c in rows],[c.low for c in rows],close)[-1],"stoch_rsi":stoch_rsi(close)[-1],"atr_ratio":a/p if a is not None else None,"ema20_distance":p/e-1 if e else None,"macd_hist_ratio":hist/p if hist is not None else None,"bollinger_width":(band[2]-band[0])/p if band else None}
    for n in (1,5,20):f["return_"+str(n)]=p/close[-n-1]-1 if len(close)>n else None
    active={}
    for event in smart_pivot_events(rows):
        z=event["zone"];side=z["side"]
        if event["event"]=="CREATED":active[side]=z
        else:active.pop(side,None)
    for side in ("BUY","SELL"):
        z=active.get(side);key=side.lower()
        f[key+"_pivot_strength"]=z["evidence_score"] if z else None
        f[key+"_pivot_distance_atr"]=(p-(z["low"]+z["high"])/2)/a if z and a else None
        f[key+"_pivot_age"]=len(rows)-1-z["confirmed_index"] if z else None
    return {"status":"RESEARCH_ONLY","features":f,"features_available_at":rows[-1].end,"missing":[k for k,v in f.items() if v is None],"external_features_connected":False}

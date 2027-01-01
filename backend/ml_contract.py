"""Framework-neutral causal dataset contract; no exchange execution."""
from math import isfinite
MARKETS=("EUR/USD","ETH/USD","ETH/BTC")
FRAMES=("M1","M5","M15","M30","H1","H4","D1","W1","MN")
def model_scope(market,frame,side,strategy,outcome):
    if market not in MARKETS or frame not in FRAMES or side not in ("BUY","SELL") or not strategy or outcome not in ("ENTRY","TP1","TP2","TP3","STOP"):raise ValueError("Invalid scope")
    return {"market":market,"timeframe":frame,"side":side,"strategy":strategy,"outcome":outcome,"adapter":"FOREX_RESEARCH" if market=="EUR/USD" else "FREQAI_RESEARCH","execution_enabled":False}
def dataset(rows,scope,features,cutoff):
    if cutoff.utcoffset() is None or not features or len(set(features))!=len(features):raise ValueError("Invalid schema")
    result=[];seen=set()
    for r in rows:
        if r["scope"]!=scope:continue
        origin,observed,end=r["origin"],r["features_available_at"],r["outcome_available_at"]
        if any(t.utcoffset() is None for t in (origin,observed,end)) or not observed<=origin<end:raise ValueError("Noncausal row")
        if end>=cutoff:continue
        if origin in seen:raise ValueError("Duplicate origin")
        seen.add(origin)
        x=[r["features"].get(k) for k in features]
        if any(v is None or not isfinite(v) for v in x):continue
        if r["outcome"] not in (0,1):raise ValueError("Invalid label")
        result.append({"origin":origin,"outcome_available_at":end,"x":x,"y":int(r["outcome"])})
    return sorted(result,key=lambda r:r["origin"])

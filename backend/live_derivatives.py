"""ETH/USD perpetual proxy, not ETH/BTC or spot positioning."""
import json
from datetime import datetime,timezone
from urllib.request import urlopen,Request
from math import isfinite
from reliability import CachedProvider

def parse_ticker(payload,observed_at):
    if observed_at.utcoffset() is None or payload.get("result")!="success":raise ValueError("Invalid response")
    matches=[x for x in payload["tickers"] if x.get("symbol")=="PF_ETHUSD"]
    if len(matches)!=1:raise ValueError("Missing instrument")
    row=matches[0]
    oi=float(row["openInterest"]);funding=float(row["fundingRate"]);mark=float(row["markPrice"])
    if not all(isfinite(x) for x in (oi,funding,mark)) or oi<0 or mark<=0:raise ValueError("Invalid ticker")
    return {"status":"OBSERVED","source":"Kraken Futures","instrument":"PF_ETHUSD","market":"ETH/USD","scope":"SINGLE_VENUE_PERPETUAL_PROXY","observed_at":observed_at.isoformat(),"open_interest_raw":oi,"funding_rate_raw":funding,"mark_price":mark,"units_verified":False,"liquidations_verified":False,"direction":None}

def _fetch(market,frame):
    req=Request("https://futures.kraken.com/derivatives/api/v3/tickers",headers={"Accept":"application/json","User-Agent":"QuantumSignalEngine/0.1"})
    with urlopen(req,timeout=10) as response:raw=response.read(4000001)
    if len(raw)>4000000:raise ValueError("Oversized response")
    return parse_ticker(json.loads(raw),datetime.now(timezone.utc))

# Cache independently of candle timeframe.
from threading import Lock
from time import monotonic
_lock=Lock()
_cached=None
def fetch_derivatives(market):
    global _cached
    if market!="ETH/USD":return {"status":"NOT_SUPPORTED","market":market}
    with _lock:
        if _cached and monotonic()-_cached[0]<60:return _cached[1]
        try:result=_fetch(market,None)
        except Exception:result={"status":"UNAVAILABLE","market":market}
        _cached=(monotonic(),result)
        return result

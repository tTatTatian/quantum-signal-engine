"""Public read-only depth snapshots; venue-specific, never global liquidity."""
import json
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from threading import Lock
from time import monotonic
from orderbook_intelligence import book_metrics
PAIRS={"ETH/USD":"ETHUSD","ETH/BTC":"ETHXBT"}
_lock=Lock()
_cache={}
def parse_depth(payload,market,observed_at):
    if market not in PAIRS or observed_at.utcoffset() is None:raise ValueError("Invalid context")
    if payload.get("error"):raise ValueError("Provider error")
    result=payload["result"]
    if len(result)!=1:raise ValueError("Unexpected pair count")
    book=next(iter(result.values()))
    bids=[(float(x[0]),float(x[1])) for x in book["bids"]]
    asks=[(float(x[0]),float(x[1])) for x in book["asks"]]
    metrics=book_metrics(bids,asks)
    return {"source":"Kraken","market":market,"observed_at":observed_at.isoformat(),"scope":"SINGLE_VENUE","metrics":metrics,"status":"OBSERVED" if metrics["status"]=="RESEARCH_ONLY" else "UNAVAILABLE"}
def fetch_depth(market):
    if market not in PAIRS:return {"status":"NOT_SUPPORTED","market":market}
    with _lock:
        now=monotonic()
        cached=_cache.get(market)
        if cached and now-cached[0]<30:return cached[1]
        try:
            req=Request("https://api.kraken.com/0/public/Depth?pair="+PAIRS[market]+"&count=100",headers={"Accept":"application/json","User-Agent":"QuantumSignalEngine/0.1"})
            with urlopen(req,timeout=10) as response:raw=response.read(1000001)
            if len(raw)>1000000:raise ValueError("Oversized response")
            result=parse_depth(json.loads(raw),market,datetime.now(timezone.utc))
        except Exception:result={"status":"UNAVAILABLE","market":market,"source":"Kraken"}
        _cache[market]=(monotonic(),result)
        return result

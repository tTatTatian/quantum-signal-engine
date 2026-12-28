from datetime import datetime,timezone
from candles import aggregate,bounds
from market_data import fetch_kraken
from forex_data import fetch_forex
from reliability import CachedProvider

crypto=CachedProvider(fetch_kraken)
forex=CachedProvider(fetch_forex)

def freshness(rows,frame,now):
    if not rows: return "UNAVAILABLE"
    start,_=bounds(now,frame)
    if rows[-1].end!=start: return "STALE"
    return "FRESH"

def get_candles(market,frame):
    now=datetime.now(timezone.utc)
    if market=="EUR/USD":
        rows=forex.get(market,frame)
    elif frame in ("MN1","W1"):
        rows=aggregate(crypto.get(market,"D1"),frame,now)
    else:
        rows=crypto.get(market,frame)
    return rows,freshness(rows,frame,now)

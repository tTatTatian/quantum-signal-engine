"""Read-only incremental snapshots; provider lookback limits remain explicit."""
from datetime import datetime,timezone
from candles import bounds,aggregate
from store import CandleStore
from market_data import fetch_kraken
from forex_data import fetch_forex
from strategy_engine import MARKETS,FRAMES
def sync(path,market,frame,as_of=None,crypto=fetch_kraken,forex=fetch_forex):
    now=as_of or datetime.now(timezone.utc)
    if now.utcoffset() is None or market not in MARKETS or frame not in FRAMES:raise ValueError("Invalid scope")
    provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
    source_frame="D1" if market!="EUR/USD" and frame in ("W1","MN") else frame
    raw=forex(market,source_frame) if market=="EUR/USD" else crypto(market,source_frame,now)
    rows=[c for c in raw if c.end<=now]
    if any(bounds(c.start,source_frame)!=(c.start,c.end) for c in rows) or any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Misaligned or overlapping candles")
    db=CandleStore(path)
    try:
        db.put(provider,market,source_frame,rows)
        if source_frame!=frame:
            rows=aggregate(db.get(provider,market,source_frame,10000),frame,now)
            db.put(provider,market,frame,rows)
        saved=[c for c in db.get(provider,market,frame,10000) if c.end<=now]
        gaps=[(a.end.isoformat(),b.start.isoformat()) for a,b in zip(saved,saved[1:]) if a.end!=b.start]
        return dict(market=market,timeframe=frame,provider=provider,received=len(raw),stored_window=len(saved),first=saved[0].start.isoformat() if saved else None,last=saved[-1].end.isoformat() if saved else None,gaps=gaps,coverage_complete=False,session_calendar_verified=False,training_authorized=False)
    finally:db.close()

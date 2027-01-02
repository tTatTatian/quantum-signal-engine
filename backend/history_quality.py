"""Read-only audit of stored candle coverage, not training authorization."""
import sqlite3,json,argparse
from pathlib import Path
from datetime import datetime,timezone
from candles import Candle,bounds
from strategy_engine import MARKETS,FRAMES
def audit(path,as_of):
    if as_of.utcoffset() is None:raise ValueError("Timezone required")
    db=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True)
    reports=[]
    try:
        for market in MARKETS:
            provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
            for frame in FRAMES:
                n=invalid=gaps=longest=segment=0;first=last=None
                for row in db.execute("SELECT start,end,o,h,l,c,v FROM candles WHERE provider=? AND market=? AND frame=? ORDER BY start",(provider,market,frame)):
                    try:
                        c=Candle(datetime.fromisoformat(row[0]),datetime.fromisoformat(row[1]),*row[2:])
                        if bounds(c.start,frame)!=(c.start,c.end) or c.end>as_of:raise ValueError("Invalid interval")
                    except (ValueError,TypeError,OverflowError):
                        invalid+=1;segment=0;continue
                    if last is not None and c.start!=last:gaps+=1;segment=0
                    first=first or c.start;last=c.end;n+=1;segment+=1;longest=max(longest,segment)
                status="EMPTY" if not n else "INVALID" if invalid else "INSUFFICIENT_HISTORY" if longest<300 else "RESEARCH_CANDIDATE"
                reports.append(dict(market=market,timeframe=frame,provider=provider,status=status,closed_candles=n,invalid=invalid,gaps=gaps,longest_contiguous=longest,first=first.isoformat() if first else None,last=last.isoformat() if last else None,training_authorized=False,session_calendar_verified=False))
    finally:db.close()
    return dict(as_of=as_of.isoformat(),reports=reports,minimum_screening_candles=300,training_authorized=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("output");a=p.parse_args()
    Path(a.output).write_text(json.dumps(audit(a.database,datetime.now(timezone.utc)),indent=2))

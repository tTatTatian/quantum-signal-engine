import argparse,json,time
from datetime import datetime,timezone,timedelta
from pathlib import Path
from dukascopy_data import fetch_day
from forex_aggregate import aggregate_fx
from forex_session import regular_fx_open
from store import CandleStore
from strategy_engine import FRAMES
def sync(path,as_of,days=14,fetch=fetch_day):
    if not 1<=days<=31:raise ValueError("Day budget")
    end=as_of.astimezone(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    provider="DUKASCOPY_BID_EXPERIMENTAL";db=CandleStore(path);reports=[]
    try:
        db.db.execute("CREATE TABLE IF NOT EXISTS forex_backfill (day TEXT PRIMARY KEY, status TEXT, attempts INTEGER)")
        db.db.commit()
        completed={r[0] for r in db.db.execute("SELECT day FROM forex_backfill WHERE status IN ('COMPLETE_V2','REGULAR_CLOSED_V2')")}
        candidates=[end-timedelta(days=i) for i in range(1,366)]
        attempts=dict(db.db.execute("SELECT day,attempts FROM forex_backfill"))
        pending=[d for d in candidates if d.isoformat() not in completed]
        pending.sort(key=lambda d:(attempts.get(d.isoformat(),0),-d.timestamp()))
        for day in pending[:days]:
            try:
                rows=fetch(day);db.put(provider,"EUR/USD","M1",rows)
                for frame in FRAMES:
                    if frame not in ("M1","W1","MN"):db.put(provider,"EUR/USD",frame,aggregate_fx(rows,frame,as_of))
                expected={day+timedelta(minutes=i) for i in range(1440) if regular_fx_open(day+timedelta(minutes=i))}
                stored={datetime.fromisoformat(r[0]) for r in db.db.execute("SELECT start FROM candles WHERE provider=? AND market='EUR/USD' AND frame='M1' AND start>=? AND start<?",(provider,day.isoformat(),(day+timedelta(days=1)).isoformat()))}
                missing=len(expected-stored)
                status="PARTIAL" if missing else "COMPLETE_V2" if expected else "REGULAR_CLOSED_V2"
                reports.append(dict(day=day.isoformat(),rows=len(rows),status=status,missing_open_minutes=missing))
            except Exception as e:reports.append(dict(day=day.isoformat(),status="UNAVAILABLE",error_type=type(e).__name__))
            with db.db:
                db.db.execute("INSERT INTO forex_backfill VALUES (?,?,1) ON CONFLICT(day) DO UPDATE SET status=excluded.status,attempts=attempts+1",(day.isoformat(),reports[-1]["status"]))
            time.sleep(.5)
        daily=[]
        for a,b,o,h,l,c,v in db.db.execute("SELECT start,end,o,h,l,c,v FROM candles WHERE provider=? AND market='EUR/USD' AND frame='M1' ORDER BY start",(provider,)):
            from candles import Candle
            daily.append(Candle(datetime.fromisoformat(a),datetime.fromisoformat(b),o,h,l,c,v))
        for frame in ("W1","MN"):db.put(provider,"EUR/USD",frame,aggregate_fx(daily,frame,as_of))
        coverage={frame:db.get(provider,"EUR/USD",frame,10000) for frame in FRAMES}
        return dict(provider=provider,days=reports,stored_window={k:len(v) for k,v in coverage.items()},session_calendar_verified=False,training_authorized=False,signal="WAIT")
    finally:db.close()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("report");a=p.parse_args()
    result=sync(a.database,datetime.now(timezone.utc))
    Path(a.report).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

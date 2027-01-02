import argparse,json,time
from datetime import datetime,timezone,timedelta
from pathlib import Path
from dukascopy_data import fetch_day
from forex_aggregate import aggregate_fx
from store import CandleStore
from strategy_engine import FRAMES
def sync(path,as_of,days=14,fetch=fetch_day):
    if not 1<=days<=31:raise ValueError("Day budget")
    end=as_of.astimezone(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    provider="DUKASCOPY_BID_EXPERIMENTAL";db=CandleStore(path);reports=[]
    try:
        acquired=[]
        for i in range(days,0,-1):
            day=end-timedelta(days=i)
            try:
                rows=fetch(day);db.put(provider,"EUR/USD","M1",rows);acquired.extend(rows)
                for frame in FRAMES:
                    if frame not in ("M1","W1","MN"):db.put(provider,"EUR/USD",frame,aggregate_fx(rows,frame,as_of))
                reports.append(dict(day=day.isoformat(),rows=len(rows),status="ACQUIRED" if rows else "EMPTY"))
            except Exception as e:reports.append(dict(day=day.isoformat(),status="UNAVAILABLE",error_type=type(e).__name__))
            time.sleep(.5)
        daily=acquired
        for frame in ("W1","MN"):db.put(provider,"EUR/USD",frame,aggregate_fx(daily,frame,as_of))
        coverage={frame:db.get(provider,"EUR/USD",frame,10000) for frame in FRAMES}
        return dict(provider=provider,days=reports,stored_window={k:len(v) for k,v in coverage.items()},session_calendar_verified=False,training_authorized=False,signal="WAIT")
    finally:db.close()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("report");a=p.parse_args()
    result=sync(a.database,datetime.now(timezone.utc))
    Path(a.report).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

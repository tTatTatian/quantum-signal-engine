"""Operator-supplied EUR/USD CSV; no claim of authenticated provider identity."""
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
from forex_archive import load
from store import CandleStore
from strategy_engine import FRAMES
def ingest(directory,database,as_of):
    db=CandleStore(database);reports=[]
    try:
        for frame in FRAMES:
            path=Path(directory)/(frame+".csv")
            if not path.is_file():
                reports.append(dict(timeframe=frame,status="MISSING"));continue
            try:
                result=load(path,"FOREX_CSV_UNVERIFIED",frame,as_of)
                rows=result["candles"]
                db.put("FOREX_CSV_UNVERIFIED","EUR/USD",frame,rows)
                reports.append(dict(timeframe=frame,status="ACQUIRED" if rows else "EMPTY",manifest=result["manifest"]))
            except Exception as e:reports.append(dict(timeframe=frame,status="UNAVAILABLE",error_type=type(e).__name__))
    finally:db.close()
    return dict(market="EUR/USD",reports=reports,training_authorized=False,signal="WAIT")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory");p.add_argument("database");p.add_argument("report");a=p.parse_args()
    result=ingest(a.directory,a.database,datetime.now(timezone.utc))
    Path(a.report).write_text(json.dumps(result,indent=2,default=lambda x:x.isoformat()))
    if not any(r["status"]=="ACQUIRED" for r in result["reports"]):raise SystemExit(1)

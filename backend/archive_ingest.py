"""Offline archive ingestion; archive identity remains unverified."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from store import CandleStore
from kraken_archive import load
from strategy_engine import FRAMES
def ingest(archive,database,as_of):
    archive=Path(archive)
    if archive.stat().st_size>4_000_000_000:raise ValueError("Archive budget exceeded")
    digest=hashlib.sha256()
    with archive.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):digest.update(chunk)
    db=CandleStore(database);reports=[]
    try:
        for market in ("ETH/USD","ETH/BTC"):
            for frame in FRAMES:
                base=dict(market=market,timeframe=frame)
                try:
                    data=load(archive,market,frame,as_of)
                    rows=data.pop("candles")
                    db.put("KRAKEN_ARCHIVE_UNVERIFIED",market,frame,rows)
                    reports.append(dict(**data,status="ACQUIRED" if rows else "EMPTY",rows=len(rows),first=rows[0].start.isoformat() if rows else None,last=rows[-1].end.isoformat() if rows else None))
                except Exception as e:reports.append(dict(**base,status="UNAVAILABLE",error_type=type(e).__name__))
    finally:db.close()
    return dict(sha256=digest.hexdigest(),reports=reports,training_authorized=False,signal="WAIT")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive");p.add_argument("database");p.add_argument("report");a=p.parse_args()
    result=ingest(a.archive,a.database,datetime.now(timezone.utc))
    Path(a.report).write_text(json.dumps(result,indent=2))
    if not any(r["status"]=="ACQUIRED" for r in result["reports"]):raise SystemExit(1)

"""Read scheduler snapshots without triggering provider requests."""
import json,sqlite3,os
from pathlib import Path
from datetime import datetime,timezone
from fastapi import APIRouter,HTTPException
from strategy_engine import MARKETS,FRAMES
router=APIRouter()
def snapshots(path,now):
    if not Path(path).is_file():return []
    with sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=2) as db:
        rows=db.execute("SELECT market,frame,due,payload FROM research_latest").fetchall()
    result=[]
    for m,f,due,payload in rows:
        p=json.loads(payload)
        if (m not in MARKETS or f not in FRAMES or p.get("market")!=m or p.get("timeframe")!=f):continue
        stale=datetime.fromisoformat(due)<=now
        result.append({**p,"signal":"WAIT","operational_authorized":False,"next_refresh_at":due,"snapshot_status":"STALE" if stale else "STORED"})
    return result
@router.get("/research")
def research(market:str|None=None,timeframe:str|None=None):
    if market is not None and market not in MARKETS or timeframe is not None and timeframe not in FRAMES:raise HTTPException(400,"Unsupported scope")
    try:rows=snapshots(os.environ.get("QSE_STATE_PATH","research.db"),datetime.now(timezone.utc))
    except (sqlite3.Error,ValueError,OSError):raise HTTPException(503,"Research storage unavailable")
    by={(p["market"],p["timeframe"]):p for p in rows}
    return [by.get((m,f),{"market":m,"timeframe":f,"status":"UNAVAILABLE","reason":"NO_SNAPSHOT","signal":"WAIT","operational_authorized":False}) for m in MARKETS for f in FRAMES if (market is None or m==market) and (timeframe is None or f==timeframe)]

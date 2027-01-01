"""Read bounded event snapshots; absence never implies neutral conditions."""
import json,os
from pathlib import Path
from datetime import datetime,timezone
from fastapi import APIRouter,HTTPException
from strategy_engine import MARKETS,FRAMES
router=APIRouter()
CATEGORIES=("Economic calendar","Breaking news","Geopolitics","Institutional flows","Whale activity","Liquidity","Derivatives","Monetary policy")
def read_events(path,now,market=None,frame=None):
    p=Path(path)
    if not p.is_file():return {"status":"NOT_CONNECTED","events":[],"coverage_verified":False}
    with p.open("rb") as f:raw=f.read(2000001)
    if len(raw)>2000000:raise ValueError("Snapshot too large")
    rows=json.loads(raw)
    if not isinstance(rows,list):raise ValueError("Invalid snapshot")
    latest={}
    for r in rows:
        if r["category"] not in CATEGORIES or not isinstance(r["source"],str) or not r["source"] or not isinstance(r["event_id"],str):continue
        t=datetime.fromisoformat(r["observed_at"]);event=datetime.fromisoformat(r["event_at"])
        if t.utcoffset() is None or event.utcoffset() is None or t>now:continue
        if market and market not in r["markets"]:continue
        if frame and frame not in r["timeframes"]:continue
        key=(r["source"],r["event_id"])
        old=latest.get(key)
        if old and t==old[0] and r!=old[1]:raise ValueError("Conflicting event")
        if not old or t>old[0]:latest[key]=(t,r)
    events=[]
    for t,r in sorted(latest.values(),key=lambda x:x[0],reverse=True)[:200]:
        events.append({k:r.get(k) for k in ("event_id","source","category","observed_at","event_at","markets","timeframes","headline","severity","observed_fact")}|{"verification_status":"SOURCE_REPORTED_UNVERIFIED","inferred_impact":None,"signal_impact":None})
    return {"status":"SNAPSHOT_ONLY","events":events,"coverage_verified":False}
@router.get("/intelligence")
def intelligence(market:str|None=None,timeframe:str|None=None):
    if (market is not None and market not in MARKETS) or (timeframe is not None and timeframe not in FRAMES):raise HTTPException(400,"Unsupported scope")
    try:return read_events(os.environ.get("QSE_EVENT_PATH","events.json"),datetime.now(timezone.utc),market,timeframe)
    except (OSError,ValueError,TypeError,KeyError):raise HTTPException(503,"Event snapshot unavailable")

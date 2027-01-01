"""Source-reported event ingestion, opt-in; no inferred directional impact."""
import os,json,tempfile,hashlib
from pathlib import Path
from datetime import datetime,timezone
from live_news import fetch_news
from external_feeds import calendar_snapshot
from macro_intelligence import normalize
from strategy_engine import MARKETS,FRAMES
def ingest(path,news=fetch_news,calendar=calendar_snapshot,microstructure=None):
    rows=[];status={}
    for source in ("CoinDesk","Federal Reserve"):
        feed=news(source);status[source]=feed["status"]
        for r in feed.get("records",[])[:200]:
            rows.append({"event_id":hashlib.sha256(r["url"].encode()).hexdigest(),"source":source,"category":"Monetary policy" if source=="Federal Reserve" else "Breaking news","markets":list(MARKETS if source=="Federal Reserve" else ("ETH/USD","ETH/BTC")),"timeframes":list(FRAMES),"headline":r["headline"][:500],"observed_fact":r["headline"][:500],"event_at":r["published_at"],"observed_at":r["observed_at"],"severity":None})
    feed=calendar();status["Trading Economics"]=feed["status"]
    for e in normalize(feed)[:500]:
        rows.append({"event_id":e.event_id,"source":e.source,"category":"Economic calendar","markets":list(e.markets),"timeframes":list(FRAMES),"headline":e.category[:500],"observed_fact":"Provider-reported calendar entry","event_at":e.event_at.isoformat(),"observed_at":e.observed_at.isoformat(),"severity":{1:"Low",2:"Medium",3:"High"}.get(e.importance)})
    if microstructure is not None:
        micro=microstructure();rows.extend(micro['events']);status.update(micro['statuses'])
    if not rows:return {"status":"NO_NEW_RECORDS","sources":status,"written":0}
    raw=json.dumps(rows,ensure_ascii=False,allow_nan=False).encode()
    if len(raw)>2000000:raise ValueError("Snapshot exceeds limit")
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return {"status":"SNAPSHOT_WRITTEN","sources":status,"written":len(rows),"coverage_verified":False}
if __name__=="__main__":
    print(json.dumps(ingest(os.environ.get("QSE_EVENT_PATH","events.json"))))

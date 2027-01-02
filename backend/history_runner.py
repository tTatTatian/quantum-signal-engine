import argparse,json,time
from pathlib import Path
from datetime import datetime,timezone
from historical_sync import sync
from strategy_engine import MARKETS,FRAMES
def run(root,markets=MARKETS,frames=FRAMES,fetch=sync,pause=2):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    now=datetime.now(timezone.utc);reports=[]
    for market in markets:
        for frame in frames:
            try:
                report=fetch(root/"history.db",market,frame,now)
                reports.append({**report,"status":"ACQUIRED" if report["stored_window"] else "EMPTY"})
            except Exception as e:
                reports.append(dict(market=market,timeframe=frame,status="UNAVAILABLE",error_type=type(e).__name__,training_authorized=False))
            if pause:time.sleep(pause)
    result=dict(as_of=now.isoformat(),reports=reports,training_authorized=False,signal="WAIT")
    (root/"coverage.json").write_text(json.dumps(result,indent=2))
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",default="history-output");a=p.parse_args()
    result=run(a.output)
    print(json.dumps(result,indent=2))
    if not any(r["status"]=="ACQUIRED" for r in result["reports"]):raise SystemExit(1)

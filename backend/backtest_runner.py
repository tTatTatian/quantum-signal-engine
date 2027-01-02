import argparse,json
from datetime import datetime,timezone
from pathlib import Path
from store import CandleStore
from strategy_engine import MARKETS,FRAMES
from backtest_orchestration import run
from unified_research import run as advanced_run
def execute(path,as_of):
    db=CandleStore(path);reports=[]
    try:
        for market in MARKETS:
            provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
            for frame in FRAMES:
                rows=[c for c in db.get(provider,market,frame,500) if c.end<=as_of]
                segment=[]
                for c in rows:
                    if segment and segment[-1].end!=c.start:segment=[]
                    segment.append(c)
                base=dict(market=market,timeframe=frame,provider=provider,available_candles=len(rows),latest_contiguous=len(segment))
                if len(segment)<150:
                    reports.append(dict(**base,status="INSUFFICIENT_HISTORY"));continue
                try:
                    result=run(market,frame,segment,segment[-1].end,segment[int(len(segment)*.7)].start,stride=10,max_origins=50)
                    try:
                        advanced=advanced_run(market,frame,segment,segment[-1].end,stride=20,max_origins=25)
                    except Exception as e:
                        advanced={"status":"UNAVAILABLE","error_type":type(e).__name__}
                    reports.append(dict(**base,status="RESEARCH_ONLY",report=result,advanced=advanced))
                except Exception as e:
                    reports.append(dict(**base,status="UNAVAILABLE",error_type=type(e).__name__))
    finally:db.close()
    return dict(reports=reports,signal="WAIT",promotion_allowed=False,mode="RECENT_CONTIGUOUS_BASELINE")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("output");a=p.parse_args()
    Path(a.output).write_text(json.dumps(execute(a.database,datetime.now(timezone.utc)),indent=2,allow_nan=False,default=lambda x:x.isoformat()))

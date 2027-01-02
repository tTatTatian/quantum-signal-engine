"""Bounded sequential research batch; failures isolated by market/timeframe."""
from datetime import datetime,timezone
from strategy_engine import MARKETS,FRAMES,research_plans
from data_service import get_candles,freshness
from combined_intelligence import combined_snapshot
from unified_external import assess
from smart_pivots import smart_pivot_events
from indicators import atr
from unified_signal_engine import evaluate
def batch(records=(),models=(),fetch=get_candles,clock=lambda:datetime.now(timezone.utc),scopes=None,registry_path=None):
    results=[]
    for market in MARKETS:
        for frame in FRAMES:
            if scopes is not None and (market,frame) not in scopes:continue
            base={"market":market,"timeframe":frame,"signal":"WAIT","operational_authorized":False}
            try:
                candles,_=fetch(market,frame)
                now=clock()
                rows=[c for c in candles if c.end<=now]
                state=freshness(rows,frame,now)
                if state!="FRESH" or len(rows)<60:
                    results.append({**base,"status":"UNAVAILABLE","reason":"INSUFFICIENT_OR_STALE_CANDLES","data_status":state});continue
                plans=research_plans(market,frame,rows,now)
                technical=combined_snapshot(rows,volume_kind="unknown",horizon=3 if frame=="MN" else 5 if frame=="W1" else 10)
                technical={**technical,"market":market,"timeframe":frame,"as_of":now.isoformat(),"research_score":technical.get("score"),"contradiction":technical.get("conflict",False)}
                external=assess(market,frame,records,now)
                result=evaluate(market,frame,technical,external,plans["plans"],smart_pivot_events(rows),rows[-1].close,atr(rows)[-1],models,now)
                if registry_path is not None:
                    try:
                        import sqlite3
                        from pathlib import Path
                        from contextlib import closing
                        from registry_inference import estimates
                        provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
                        with closing(sqlite3.connect(Path(registry_path).resolve().as_uri()+"?mode=ro",uri=True)) as registry:
                            result["registry_research"]=estimates(registry,market,frame,result["buy"]+result["sell"],rows,provider,now)
                    except Exception as exc:
                        result["registry_research"]={"status":"UNAVAILABLE","reason":type(exc).__name__,"signal":"WAIT"}
                results.append({**base,**result,"status":"RESEARCH_ONLY","data_status":state})
            except Exception as exc:
                results.append({**base,"status":"UNAVAILABLE","reason":"SCOPE_PROCESSING_FAILED","error_type":type(exc).__name__})
    return results

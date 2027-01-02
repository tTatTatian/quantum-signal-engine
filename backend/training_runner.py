import argparse,json
from datetime import datetime,timezone
from pathlib import Path
from store import CandleStore
from strategy_engine import MARKETS,FRAMES
from ml_replay import replay
from ml_training import run
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'))
from train_candidates import compare
FEATURES=("rsi","stochastic","stoch_rsi","atr_ratio","ema20_distance","macd_hist_ratio","bollinger_width","return_1","return_5","return_20")
def execute(path,root,as_of):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    db=CandleStore(path);reports=[]
    try:
        for market in MARKETS:
            provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
            for frame in FRAMES:
                segment=[]
                for c in db.get(provider,market,frame,2000):
                    if c.end>as_of:continue
                    if segment and segment[-1].end!=c.start:segment=[]
                    segment.append(c)
                base=dict(market=market,timeframe=frame,candles=len(segment))
                if len(segment)<300:
                    reports.append(dict(**base,status="INSUFFICIENT_HISTORY"));continue
                try:
                    stride=max(1,(len(segment)-60+399)//400)
                    data=replay(market,frame,segment,(),segment[-1].end,FEATURES,stride=stride,max_origins=400)
                    split=segment[int(len(segment)*.7)].start
                    results=[]
                    for dataset in data["datasets"]:
                        scope=dataset["manifest"]["scope"]
                        try:results.append(dict(scope=scope,result=run(dataset,root,split)))
                        except Exception as e:results.append(dict(scope=scope,result=dict(status="UNAVAILABLE",error_type=type(e).__name__)))
                        if market!="EUR/USD":
                            try:results[-1]["comparison"]=compare(dataset,split)
                            except Exception as e:results[-1]["comparison"]=dict(status="UNAVAILABLE",error_type=type(e).__name__)
                    reports.append(dict(**base,status="RESEARCH_ONLY",labels=data["labels"],replay_origins=data["snapshots"],replay_stride=stride,models=results))
                except Exception as e:reports.append(dict(**base,status="UNAVAILABLE",error_type=type(e).__name__))
    finally:db.close()
    return dict(reports=reports,signal="WAIT",promotion_allowed=False,external_features_connected=False,confirmation_integrated=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("output");a=p.parse_args()
    root=Path(a.output)
    result=execute(a.database,root/"models",datetime.now(timezone.utc))
    (root/"training.json").write_text(json.dumps(result,indent=2,allow_nan=False,default=lambda x:x.isoformat()))

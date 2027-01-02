import argparse,json,hashlib
from datetime import datetime,timezone,timedelta
from forex_session import regular_fx_open
from pathlib import Path
from store import CandleStore
from strategy_engine import MARKETS,FRAMES
from ml_replay import replay
from ml_training import run
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'))
from train_candidates import compare
FEATURES=("rsi","stochastic","stoch_rsi","atr_ratio","ema20_distance","macd_hist_ratio","bollinger_width","return_1","return_5","return_20")
def contiguous_segment(rows,market,as_of):
    segment=[]
    for c in rows:
        if c.end>as_of:continue
        if segment and segment[-1].end!=c.start:
            t=segment[-1].end
            closed=market=="EUR/USD" and timedelta(0)<c.start-t<=timedelta(days=3)
            while closed and t<c.start:
                if regular_fx_open(t):closed=False;break
                t+=timedelta(minutes=1)
            if not closed:segment=[]
        segment.append(c)
    return segment
def execute(path,root,as_of,scope_budget=3,model_budget=12):
    if not 1<=scope_budget<=27 or not 1<=model_budget<=90:raise ValueError('Invalid training budget')
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    db=CandleStore(path);reports=[]
    try:
        db.db.execute('CREATE TABLE IF NOT EXISTS training_progress (scope TEXT PRIMARY KEY, attempts INTEGER NOT NULL)')
        db.db.execute("CREATE TABLE IF NOT EXISTS research_versions (identity TEXT PRIMARY KEY, scope TEXT NOT NULL, provider TEXT NOT NULL, dataset_id TEXT NOT NULL, report TEXT NOT NULL, artifact BLOB, created_at TEXT NOT NULL)")
        db.db.commit()
        progress=dict(db.db.execute('SELECT scope,attempts FROM training_progress'))
        scopes=sorted(((m,f) for m in MARKETS for f in FRAMES),key=lambda x:(progress.get('|'.join(x),0),x))[:scope_budget]
        for market in MARKETS:
            provider="OANDA_PRACTICE_MID" if market=="EUR/USD" else "KRAKEN_SPOT"
            for frame in FRAMES:
                if (market,frame) not in scopes:continue
                with db.db:
                    db.db.execute('INSERT INTO training_progress VALUES (?,1) ON CONFLICT(scope) DO UPDATE SET attempts=attempts+1', (market+'|'+frame,))
                providers=[provider] if market!="EUR/USD" else [provider,"DUKASCOPY_BID_EXPERIMENTAL"]
                segments=[(p,contiguous_segment(db.get(p,market,frame,2000),market,as_of)) for p in providers]
                selected,segment=max(segments,key=lambda x:len(x[1]))
                base=dict(market=market,timeframe=frame,candles=len(segment),provider=selected,session_calendar_verified=False if market=="EUR/USD" else None,experimental_source=selected=="DUKASCOPY_BID_EXPERIMENTAL")
                if len(segment)<300:
                    reports.append(dict(**base,status="INSUFFICIENT_HISTORY"));continue
                try:
                    stride=max(1,(len(segment)-60+399)//400)
                    data=replay(market,frame,segment,(),segment[-1].end,FEATURES,stride=stride,max_origins=400)
                    split=segment[int(len(segment)*.7)].start
                    results=[]
                    def key(d):
                        return json.dumps(d["manifest"]["scope"],sort_keys=True)
                    candidates=sorted(data["datasets"],key=lambda d:(progress.get(key(d),0),key(d)))[:model_budget]
                    for dataset in candidates:
                        with db.db:
                            db.db.execute('INSERT INTO training_progress VALUES (?,1) ON CONFLICT(scope) DO UPDATE SET attempts=attempts+1',(key(dataset),))
                        scope=dataset["manifest"]["scope"]
                        identity=hashlib.sha256(json.dumps(["v2",selected,dataset["dataset_id"],split.isoformat()],separators=(",",":")).encode()).hexdigest()
                        previous=db.db.execute("SELECT report,artifact FROM research_versions WHERE identity=?",(identity,)).fetchone()
                        if previous:
                            report=json.loads(previous[0])
                            if previous[1]:
                                model_id=report["result"]["model_id"]
                                if hashlib.sha256(previous[1]).hexdigest()!=model_id:raise ValueError("Stored model integrity failure")
                                (root/(model_id+".json")).write_bytes(previous[1])
                            results.append(dict(report,reused=True))
                            continue
                        try:results.append(dict(scope=scope,result=run(dataset,root,split)))
                        except Exception as e:results.append(dict(scope=scope,result=dict(status="UNAVAILABLE",error_type=type(e).__name__)))
                        try:results[-1]["comparison"]=compare(dataset,split)
                        except Exception as e:results[-1]["comparison"]=dict(status="UNAVAILABLE",error_type=type(e).__name__)
                        report=results[-1]
                        if report["result"].get("status")=="RESEARCH_ONLY" and report["comparison"].get("status")=="RESEARCH_ONLY":
                            artifact=(root/(report["result"]["model_id"]+".json")).read_bytes()
                            with db.db:
                                db.db.execute("INSERT OR IGNORE INTO research_versions VALUES (?,?,?,?,?,?,?)",(identity,key(dataset),selected,dataset["dataset_id"],json.dumps(report,allow_nan=False),artifact,as_of.isoformat()))
                    reports.append(dict(**base,status="RESEARCH_ONLY",labels=data["labels"],replay_origins=data["snapshots"],replay_stride=stride,eligible_datasets=len(data["datasets"]),deferred_datasets=len(data["datasets"])-len(candidates),models=results))
                except Exception as e:reports.append(dict(**base,status="UNAVAILABLE",error_type=type(e).__name__))
    finally:db.close()
    return dict(reports=reports,signal="WAIT",promotion_allowed=False,external_features_connected=False,confirmation_integrated=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("database");p.add_argument("output");a=p.parse_args()
    root=Path(a.output)
    result=execute(a.database,root/"models",datetime.now(timezone.utc))
    (root/"training.json").write_text(json.dumps(result,indent=2,allow_nan=False,default=lambda x:x.isoformat()))

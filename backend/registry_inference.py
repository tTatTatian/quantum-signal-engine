"""Experimental registry estimates, separate from authorized signal probabilities."""
import hashlib,json,sys
from datetime import datetime,timedelta
from pathlib import Path
from ml_contract import model_scope
from ml_features import snapshot
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"research"))

def estimates(connection,market,frame,plans,candles,provider,as_of):
    from candidate_inference import predict
    features=snapshot(candles,as_of)["features"]
    result=[]
    for plan in plans:
        outcomes={}
        for outcome in ("ENTRY","TP1","TP2","TP3","STOP"):
            scope=model_scope(market,frame,plan["side"],plan["type"],outcome)
            value=dict(status="UNAVAILABLE",probability=None,conditional_on_fill=outcome!="ENTRY")
            try:
                rows=connection.execute("SELECT dataset_id,report,created_at FROM research_versions WHERE scope=? AND provider=? AND created_at<=? ORDER BY created_at DESC LIMIT 2",(json.dumps(scope,sort_keys=True),provider,as_of.isoformat())).fetchall()
                if rows and (len(rows)==1 or rows[0][2]!=rows[1][2]):
                    dataset_id,raw,created=rows[0]
                    if datetime.fromisoformat(created)>as_of:raise ValueError("Future model")
                    report=json.loads(raw)["comparison"]
                    age=as_of-datetime.fromisoformat(created)
                    if age>timedelta(days=7):raise ValueError("Stale research model")
                    if report["status"]!="RESEARCH_ONLY" or report["test_samples"]<30 or report["ensemble"]["calibration_samples"]<30 or not 0<=report["ensemble"]["calibrated_brier"]<report["baseline_brier"]<=1:raise ValueError("Performance gate")
                    cols=report["artifacts"]["feature_columns"]
                    mapped={k:features[k.removeprefix("%-qse_")] for k in cols}
                    digest=hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
                    prediction=predict(report,scope,mapped,dataset_id,digest)
                    value.update(prediction,conditional_on_fill=outcome!="ENTRY",registry_integrity_independently_verified=False,model_created_at=created)
            except Exception as e:
                value["reason"]=type(e).__name__
            outcomes[outcome]=value
        result.append(dict(side=plan["side"],strategy=plan["type"],outcomes=outcomes))
    return dict(market=market,timeframe=frame,provider=provider,estimates=result,signal="WAIT",promotion_allowed=False)

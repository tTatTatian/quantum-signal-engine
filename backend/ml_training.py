"""Train research artifacts from versioned datasets with a fixed holdout."""
from datetime import datetime
from hashlib import sha256
import json
from ml_baseline import train
from ml_registry import save
def run(dataset,root,cutoff):
    m=dataset["manifest"]
    digest=sha256(json.dumps(m,sort_keys=True,default=lambda x:x.isoformat(),allow_nan=False).encode()).hexdigest()
    if digest!=dataset["dataset_id"]:raise ValueError("Dataset integrity failure")
    end=datetime.fromisoformat(m["cutoff"])
    if cutoff.utcoffset() is None or end.utcoffset() is None or cutoff>=end:raise ValueError("Invalid split")
    rows=[]
    for r in m["rows"]:
        row=dict(r)
        for k in ("origin","outcome_available_at"):
            if isinstance(row[k],str):row[k]=datetime.fromisoformat(row[k])
        if row["outcome_available_at"]>=end:raise ValueError("Outcome outside dataset cutoff")
        if len(row["x"])!=len(m["features"]):raise ValueError("Feature schema mismatch")
        rows.append(row)
    result=train(rows,cutoff)
    if result["status"]!="RESEARCH_ONLY":return result
    metrics={k:result[k] for k in ("train_samples","test_samples","brier","baseline_brier")}
    metrics["split_cutoff"]=cutoff.isoformat()
    key=save(root,m["scope"],digest,m["features"],result["model"],metrics)
    return {"status":"RESEARCH_ONLY","model_id":key,"dataset_id":digest,"scope":m["scope"],"metrics":metrics,"beats_constant_baseline":metrics["brier"]<metrics["baseline_brier"],"calibration_completed":False,"promotion_allowed":False,"confidence":None}

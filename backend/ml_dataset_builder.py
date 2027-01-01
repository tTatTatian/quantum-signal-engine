"""Join point-in-time feature snapshots to explicitly scoped completed labels."""
from ml_contract import dataset
from hashlib import sha256
import json
def build(snapshots,labels,scope,features,cutoff):
    index={}
    for s in snapshots:
        if (s["market"],s["timeframe"])!=(scope["market"],scope["timeframe"]):continue
        t=s["origin"]
        if t.utcoffset() is None:raise ValueError("Invalid origin")
        if t>=cutoff:continue
        if t in index:raise ValueError("Duplicate snapshot")
        index[t]=s
    rows=[];missing=0
    for label in labels:
        if label["scope"]!=scope or label["outcome_available_at"]>=cutoff:continue
        s=index.get(label["origin"])
        if s is None:missing+=1;continue
        rows.append({**label,"features":s["features"],"features_available_at":s["features_available_at"]})
    data=dataset(rows,scope,features,cutoff)
    manifest={"schema_version":1,"scope":scope,"features":list(features),"cutoff":cutoff.isoformat(),"rows":data}
    digest=sha256(json.dumps(manifest,sort_keys=True,default=lambda x:x.isoformat(),allow_nan=False).encode()).hexdigest()
    return {"status":"RESEARCH_ONLY","dataset_id":digest,"manifest":manifest,"missing_snapshots":missing,"incomplete_feature_rows":len(rows)-len(data),"training_authorized":False}

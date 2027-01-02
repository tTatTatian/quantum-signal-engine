"""Offline pandas bridge; does not invoke FreqAI training or trading."""
import hashlib,json
from math import isfinite
import pandas as pd
def export(dataset,split):
    m=dataset["manifest"]
    digest=hashlib.sha256(json.dumps(m,sort_keys=True,default=lambda x:x.isoformat(),allow_nan=False).encode()).hexdigest()
    if digest!=dataset["dataset_id"]:raise ValueError("Dataset integrity failure")
    scope=m["scope"]
    adapters={"ETH/USD":"FREQAI_RESEARCH","ETH/BTC":"FREQAI_RESEARCH","EUR/USD":"FOREX_RESEARCH"}
    if scope["market"] not in adapters or scope["adapter"]!=adapters[scope["market"]] or scope["execution_enabled"] is not False:raise ValueError("Invalid research scope")
    names=m["features"]
    if not names or len(set(names))!=len(names):raise ValueError("Invalid features")
    cut=pd.Timestamp(split);end=pd.Timestamp(m["cutoff"])
    if cut.tzinfo is None or end.tzinfo is None or cut>=end:raise ValueError("Invalid split")
    cols=["%-qse_"+n for n in names]
    target="&-qse_"+scope["side"].lower()+"_"+scope["strategy"].lower()+"_"+scope["outcome"].lower()
    train=[];test=[];last=None;purged=0
    for r in m["rows"]:
        o=pd.Timestamp(r["origin"]);e=pd.Timestamp(r["outcome_available_at"])
        if o.tzinfo is None or e.tzinfo is None or not o<e<end or (last is not None and o<=last):raise ValueError("Invalid chronology")
        last=o
        if len(r["x"])!=len(cols) or any(not isfinite(v) for v in r["x"]) or r["y"] not in (0,1):raise ValueError("Invalid row")
        row={"date":o,**dict(zip(cols,r["x"])),target:r["y"]}
        if e<cut:train.append(row)
        elif o>=cut:test.append(row)
        else:purged+=1
    columns=["date",*cols,target]
    return {"train":pd.DataFrame(train,columns=columns),"test":pd.DataFrame(test,columns=columns),"feature_columns":cols,"target_column":target,"purged":purged,"scope":scope,"dataset_id":digest,"execution_enabled":False}

"""Join verified external snapshots and closed structural features."""
from ml_features import snapshot
from market_structure import structure
from unified_external import assess,GROUPS
from indicators import atr
def extract(market,frame,candles,records,as_of):
    base=snapshot(candles,as_of)
    if base["status"]=="UNAVAILABLE":return base
    rows=[c for c in candles if c.end<=as_of]
    s=structure(rows)[-1];p=rows[-1].close;a=atr(rows)[-1]
    f=dict(base["features"])
    f["structure_trend"]=s["trend"]
    for name in ("BOS_UP","BOS_DOWN","CHOCH_UP","CHOCH_DOWN"):f[name.lower()]=int(s["event"]==name)
    for name in ("support","resistance"):f[name+"_distance_atr"]=(p-s[name])/a if a and s[name] is not None else None
    ext=assess(market,frame,records,as_of)
    for g in GROUPS:
        v=ext["groups"][g]
        f["external_"+g+"_score"]=v.get("score")
        f["external_"+g+"_verified"]=int(v["status"]=="FRESH_VERIFIED")
    f["external_coverage"]=ext["coverage"]
    f["external_contradiction"]=int(ext["contradiction"])
    f["external_risk_count"]=len(ext["risk_groups"])
    return {**base,"market":market,"timeframe":frame,"features":f,"features_available_at":as_of,"missing":[k for k,v in f.items() if v is None],"external_features_connected":True,"external_source_status":ext["groups"]}

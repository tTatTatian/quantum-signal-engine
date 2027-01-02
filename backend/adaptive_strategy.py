"""Separate validation-only selection from subsequent holdout diagnostics."""
from directional_optimization import select
from adaptive_weights import propose
def evaluate(market,frame,validation_records,monitoring_records,as_of):
    selection=select(market,frame,validation_records,as_of)
    result={}
    for side in ("BUY","SELL"):
        eligible=selection["strategies"][side]
        # Monitoring evidence must identify the already selected configuration.
        matched=[]
        for r in monitoring_records:
            if r.get("side")!=side or r.get("market")!=market or r.get("timeframe")!=frame:continue
            candidate=eligible.get(r.get("strategy"),{}).get("selected")
            if not candidate or r.get("config_id")!=candidate["config_id"] or r.get("exit")!=candidate["exit"]:continue
            if r.get("monitoring_only") is not True or r.get("point_in_time_verified") is not True:continue
            if r.get("expires_at") is None or not r["available_at"]<=as_of<r["expires_at"]:continue
            matched.append(r)
        diagnostics=propose(market,frame,side,matched,as_of)
        result[side]={"selection":eligible,"monitoring":diagnostics,"operational_weights":{}}
    return {"market":market,"timeframe":frame,"directions":result,"status":"RESEARCH_ONLY","signal":"WAIT","promotion_allowed":False,"regime_adaptation_verified":False}

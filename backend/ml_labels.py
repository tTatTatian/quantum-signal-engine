"""Derive binary labels from completed hypothetical simulations."""
from ml_contract import model_scope
from math import isfinite
def labels(market,frame,side,strategy,origin,result,as_of):
    if origin.utcoffset() is None or as_of.utcoffset() is None or origin>as_of:raise ValueError("Invalid chronology")
    if result.get("complete") is not True:return []
    end=result["outcome_available_at"]
    if end.utcoffset() is None or end<=origin:raise ValueError("Invalid outcome time")
    if end>as_of:return []
    filled=result["filled"]
    if type(filled) is not bool:raise ValueError("Invalid fill")
    outcomes={"ENTRY":int(filled)}
    metrics={}
    if filled:
        hits=result["targets_hit"]
        if list(hits)!=list(range(1,len(hits)+1)) or len(hits)>3 or type(result["stopped"]) is not bool:raise ValueError("Invalid outcome")
        outcomes.update({f"TP{i}":int(i in hits) for i in (1,2,3)})
        outcomes["STOP"]=int(result["stopped"])
        metrics={k:result[k] for k in ("net_r","mae_r","mfe_r","bars_to_entry","bars_to_exit")}
        if any(not isfinite(v) for v in metrics.values()):raise ValueError("Invalid metrics")
    return [{"scope":model_scope(market,frame,side,strategy,k),"origin":origin,"outcome_available_at":end,"outcome":v,"conditional_on_fill":k!="ENTRY","simulation_metrics":metrics,"label_policy":"HYPOTHETICAL_STOP_FIRST"} for k,v in outcomes.items()]

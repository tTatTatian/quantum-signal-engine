"""Unified research orchestration; never authorizes live signals."""
from master_intelligence import fuse
from master_entries import integrate
from entry_ranking import rank
from ml_contract import model_scope
from ml_ensemble import combine
from ensemble_calibration import apply
from model_authorization import assess
def evaluate(market,frame,technical,external,plans,pivot_events,price,atr,models,as_of,cost_bps=10):
    master=fuse(market,frame,technical,external,as_of)
    integrated=integrate(master,plans,pivot_events,as_of)
    ranked=rank(integrated["plans"],price,atr,as_of,cost_bps)
    for p in ranked:
        outcomes={}
        for outcome in ("ENTRY","TP1","TP2","TP3","STOP"):
            scope=model_scope(market,frame,p["side"],p["type"],outcome)
            matches=[m for m in models if m["scope"]==scope]
            if len(matches)!=1:
                outcomes[outcome]={"status":"MISSING_OR_AMBIGUOUS","probability":None};continue
            m=matches[0];version=m["version"]
            gate=assess(scope,version,m["evidence"],as_of)
            ensemble=combine(scope,m["predictions"],as_of)
            probability=None
            if gate["status"]=="RESEARCH_ELIGIBLE" and ensemble["status"]=="RESEARCH_ONLY" and all(x.get("ensemble_version")==version for x in m["predictions"]):
                probability=apply(m["calibration"],scope,version,ensemble["probability"],as_of)
            outcomes[outcome]={"status":"RESEARCH_ESTIMATE" if probability is not None else "UNAVAILABLE","probability":probability,"conditional_on_fill":outcome!="ENTRY","gate":gate,"ensemble":ensemble}
        p["predictive_outcomes"]=outcomes
    return {"market":market,"timeframe":frame,"as_of":as_of.isoformat(),"master":master,"buy":[p for p in ranked if p["side"]=="BUY"],"sell":[p for p in ranked if p["side"]=="SELL"],"signal":"WAIT","confidence":None,"operational_authorized":False}

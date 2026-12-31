"""Research fusion only; no calibrated probabilities or executable signals."""
from datetime import datetime
from math import isfinite
from macro_regime import WEIGHTS
from unified_external import MARKETS

def fuse(market,frame,technical,external,as_of):
    if market not in MARKETS or frame not in WEIGHTS or as_of.utcoffset() is None:raise ValueError("Invalid context")
    reasons=[]
    def check(record,name):
        if record.get("market")!=market or record.get("timeframe")!=frame:
            reasons.append(name+"_SCOPE_MISMATCH");return None
        try:t=datetime.fromisoformat(record["as_of"])
        except (ValueError,TypeError,KeyError):reasons.append(name+"_TIME_MISSING");return None
        if t.utcoffset() is None or t!=as_of:
            reasons.append(name+"_SNAPSHOT_MISMATCH");return None
        score=record.get("research_score")
        coverage=record.get("coverage",0)
        if not isfinite(coverage) or not 0<=coverage<=1:raise ValueError("Invalid coverage")
        if score is not None and (not isfinite(score) or not -1<=score<=1):raise ValueError("Invalid score")
        if coverage<.75 or score is None:reasons.append(name+"_INSUFFICIENT_EVIDENCE");return None
        if record.get("contradiction"):reasons.append(name+"_CONTRADICTION");return None
        return score
    a=check(technical,"TECHNICAL");b=check(external,"EXTERNAL")
    if external.get("risk_groups"):reasons.append("EXTERNAL_EVENT_RISK")
    if external.get("directional_coverage",0)<.75:reasons.append("EXTERNAL_DIRECTIONAL_COVERAGE")
    if a is not None and b is not None and a*b<0 and min(abs(a),abs(b))>=.3:reasons.append("CROSS_DOMAIN_CONTRADICTION")
    w=WEIGHTS[frame]
    score=None if reasons or a is None or b is None else a*(1-w)+b*w
    scenario="WAIT" if score is None or abs(score)<.4 else "BULLISH_CANDIDATE" if score>0 else "BEARISH_CANDIDATE"
    return {"market":market,"timeframe":frame,"as_of":as_of.isoformat(),"status":"RESEARCH_ONLY","scenario":scenario,"research_score":score,"technical_weight":1-w,"external_weight":w,"blocked_reasons":reasons,"signal":"WAIT","confidence":None}

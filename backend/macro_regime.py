"""Provisional grouped macro evidence; scores are not probabilities."""
from math import isfinite
from datetime import datetime
WEIGHTS={"M1":.05,"M5":.08,"M15":.12,"M30":.15,"H1":.20,"H4":.30,"D1":.40,"W1":.50,"MN":.60}
GROUPS=("risk","policy","liquidity","rotation")
def regime(evidence,frame,as_of,minimum_coverage=.75):
    if frame not in WEIGHTS or as_of.utcoffset() is None or not 0<minimum_coverage<=1:raise ValueError("Invalid settings")
    scores={}
    for group in GROUPS:
        item=evidence.get(group)
        if not item:continue
        value=item["score"];observed=item["observed_at"];expires=item["expires_at"]
        if any(t.utcoffset() is None for t in (observed,expires)) or not isfinite(value) or not -1<=value<=1:raise ValueError("Invalid evidence")
        if observed<=as_of<expires and item.get("verified") is True:scores[group]=value
    coverage=len(scores)/len(GROUPS)
    score=sum(scores.values())/len(scores) if scores else None
    conflict=any(x>=.5 for x in scores.values()) and any(x<=-.5 for x in scores.values())
    label="UNKNOWN"
    if coverage>=minimum_coverage and not conflict:
        label="RISK_ON_CANDIDATE" if score>=.4 else "RISK_OFF_CANDIDATE" if score<=-.4 else "MIXED"
    return {"status":"RESEARCH_ONLY","timeframe":frame,"groups":scores,"coverage":coverage,"score":score,"contradiction":conflict,"regime":label,"provisional_macro_weight":WEIGHTS[frame],"signal":"WAIT","confidence":None}

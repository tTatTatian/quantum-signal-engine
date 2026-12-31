"""Research exit policy. Decisions on closed bars become effective next bar."""
from math import isfinite
GROUPS=("momentum","structure","pivot","liquidity","external")
def assess_exit(side,evidence,as_of):
    if side not in ("BUY","SELL") or as_of.utcoffset() is None:raise ValueError("Invalid context")
    adverse=[];available=[];emergency=False
    for group in GROUPS:
        r=evidence.get(group)
        if r is None:continue
        observed=r["observed_at"];expires=r["expires_at"]
        if any(t.utcoffset() is None for t in (observed,expires)) or expires<=observed:raise ValueError("Invalid chronology")
        if not observed<=as_of<expires or r.get("verified") is not True:continue
        score=r.get("score")
        if score is None:continue
        if not isfinite(score) or not -1<=score<=1:raise ValueError("Invalid score")
        available.append(group)
        if score*(-1 if side=="BUY" else 1)>=.6:adverse.append(group)
        if group=="external" and r.get("high_risk") is True:emergency=True
    structural=any(g in adverse for g in ("structure","pivot"))
    # Structure and pivot are correlated; count as one family.
    families=int(structural)+sum(g in adverse for g in ("momentum","liquidity","external"))
    action="HOLD_RESEARCH"
    if families>=2 and structural:action="EXIT_CANDIDATE"
    elif adverse or emergency:action="REVIEW_PROTECTION"
    elif len(available)<3:action="INSUFFICIENT_EVIDENCE"
    return {"status":"RESEARCH_ONLY","action":action,"adverse_groups":adverse,"available_groups":available,"coverage":len(available)/len(GROUPS),"external_risk":emergency,"effective":"NEXT_BAR","confidence":None,"signal":"WAIT"}

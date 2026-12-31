"""Headline classification is a research heuristic, not verified market impact."""
from datetime import datetime
from hashlib import sha256
import re
RULES={"GEOPOLITICS":("war","ceasefire","sanctions","military","invasion"),"MONETARY_POLICY":("federal reserve","ecb","interest rate","rate cut","rate hike"),"REGULATION":("sec","regulation","regulatory","lawsuit"),"INSTITUTIONAL":("etf","institutional","asset manager"),"SECURITY":("exploit","hack","breach"),"LIQUIDITY":("liquidity","liquidation","withdrawal")}
def classify(headline):
    text=headline.casefold()
    return [k for k,terms in RULES.items() if any(re.search(r"\b"+re.escape(t)+r"\b",text) for t in terms)]
def snapshot(records,as_of,max_age_seconds=86400):
    if as_of.utcoffset() is None or max_age_seconds<=0:raise ValueError("Invalid window")
    groups={}
    for r in records:
        try:
            published=datetime.fromisoformat(r["published_at"].replace("Z","+00:00"))
            observed=datetime.fromisoformat(r["observed_at"].replace("Z","+00:00"))
            if published.utcoffset() is None or observed.utcoffset() is None or not published<=observed<=as_of:continue
            if (as_of-published).total_seconds()>max_age_seconds:continue
            title=r["headline"].strip();source=r["source"].strip()
            if not title or not source:continue
        except (ValueError,TypeError,KeyError,AttributeError):continue
        key=sha256(" ".join(re.findall(r"\w+",title.casefold())).encode()).hexdigest()
        g=groups.setdefault(key,{"id":key,"headline":title,"categories":classify(title),"sources":[],"direction":None,"impact_verified":False,"status":"RESEARCH_ONLY"})
        g["sources"].append({"source":source,"published_at":published.isoformat(),"observed_at":observed.isoformat(),"url":r.get("url")})
    return {"status":"RESEARCH_ONLY","events":list(groups.values()),"coverage_verified":False,"signal":"WAIT"}

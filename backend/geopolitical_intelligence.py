"""Conservative headline evidence grouping; no causal or directional claims."""
from datetime import datetime,timedelta
import re,hashlib
RULES={"SANCTIONS":("sanction","embargo"),"CONFLICT":("military","ceasefire","invasion","armed conflict"),"TRADE_POLICY":("tariff","trade restriction"),"MONETARY_POLICY":("interest rate","central bank","monetary policy"),"POLITICAL_RISK":("election","government shutdown","political crisis")}
def assess(records,registry,as_of,max_age=timedelta(days=7)):
    if as_of.utcoffset() is None or max_age.total_seconds()<=0:raise ValueError("Invalid time")
    groups={}
    for r in records:
        observed=datetime.fromisoformat(r["observed_at"]);published=datetime.fromisoformat(r["published_at"])
        if observed.utcoffset() is None or published.utcoffset() is None or not as_of-max_age<=published<=observed<=as_of:continue
        headline=r["headline"].strip()
        normalized=" ".join(re.findall(r"\w+",headline.casefold()))
        categories=[k for k,terms in RULES.items() if any(re.search(r"\b"+re.escape(term)+r"s?\b",normalized) for term in terms)]
        if not categories:continue
        source=r["source"];meta=registry.get(source,{})
        known=meta.get("known_at")
        registered=bool(known and known.utcoffset() is not None and known<=observed and meta.get("verified") is True)
        key=hashlib.sha256(normalized.encode()).hexdigest()
        g=groups.setdefault(key,{"id":key,"headline":headline,"categories":categories,"sources":set(),"registered_publishers":set(),"first_observed_at":observed})
        g["sources"].add(source)
        if registered and meta.get("publisher_group"):g["registered_publishers"].add(meta["publisher_group"])
        g["first_observed_at"]=min(g["first_observed_at"],observed)
    events=[]
    for g in groups.values():
        events.append({**g,"sources":sorted(g["sources"]),"registered_publishers":sorted(g["registered_publishers"]),"first_observed_at":g["first_observed_at"].isoformat(),"status":"MULTIPLE_REGISTERED_PUBLISHERS" if len(g["registered_publishers"])>=2 else "SOURCE_REPORTED","independent_corroboration_verified":False,"market_relevance_candidates":["EUR/USD","ETH/USD","ETH/BTC"],"direction":None,"impact_verified":False})
    return {"events":events,"coverage_verified":False,"signal":"WAIT"}

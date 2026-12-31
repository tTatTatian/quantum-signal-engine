"""Research context, not sentiment predictions or private investor intentions."""
from datetime import datetime,timedelta
from macro_reactions import reaction
from news_intelligence import classify
WINDOWS={"M1":15,"M5":30,"M15":60,"M30":120,"H1":240,"H4":720,"D1":1440,"W1":10080,"MN":44640}
def context(events,market,frame,candles,as_of):
    if market not in ("EUR/USD","ETH/USD","ETH/BTC") or frame not in WINDOWS or as_of.utcoffset() is None:raise ValueError("Invalid context")
    output=[]
    for e in events:
        sources=[]
        for s in e.get("sources",[]):
            try:
                p=datetime.fromisoformat(s["published_at"]);o=datetime.fromisoformat(s["observed_at"])
                if p.utcoffset() is not None and o.utcoffset() is not None and p<=o<=as_of and as_of-o<=timedelta(minutes=WINDOWS[frame]):sources.append((o,s))
            except (ValueError,TypeError,KeyError):continue
        if not sources:continue
        observed=min(o for o,s in sources)
        categories=classify(e["headline"])
        relevance="DIRECT_CANDIDATE" if market=="EUR/USD" and "MONETARY_POLICY" in categories else "CONTEXT_CANDIDATE"
        outcome=reaction(candles,observed,as_of,horizon=3,pre_bars=3)
        output.append({"id":e["id"],"headline":e["headline"],"categories":categories,"relevance":relevance,"first_observed_at":observed.isoformat(),"distinct_source_labels":len({s["source"] for o,s in sources}),"observed_reaction":outcome,"sentiment":None,"anticipated":None,"investor_intent":None,"impact_verified":False})
    return {"market":market,"timeframe":frame,"events":output,"status":"RESEARCH_ONLY","signal":"WAIT","confidence":None}

"""Research events from supplied finalized observations, not a chain scanner."""
from decimal import Decimal
from datetime import timedelta
from statistics import median
from onchain_flows import summarize_transfers
from stablecoin_intelligence import supply_change
def observe(transfers,labels,supplies,as_of,window=timedelta(hours=1)):
    if as_of.utcoffset() is None or window.total_seconds()<=0:raise ValueError("Invalid window")
    start=as_of-window;unique={}
    for t in transfers:
        if not t.finalized or t.observed_at>as_of:continue
        key=(t.chain_id,t.tx_hash.lower(),t.index)
        if key in unique and unique[key]!=t:raise ValueError("Conflicting transfer")
        unique[key]=t
    rows=list(unique.values());events=[]
    def emit(key,category,headline,fact,markets):
        events.append({"event_id":key,"source":"Supplied on-chain observations","category":category,"headline":headline,"observed_fact":fact,"markets":markets,"timeframes":["H1","H4","D1","W1","MN"],"event_at":as_of.isoformat(),"observed_at":as_of.isoformat(),"severity":None})
    for chain,asset in sorted({(t.chain_id,t.asset) for t in rows}):
        if asset not in ("ETH","WETH","WBTC","USDC","USDT","DAI","EURC"):continue
        scoped=[t for t in rows if (t.chain_id,t.asset)==(chain,asset)]
        markets=["EUR/USD"] if asset=="EURC" else ["ETH/USD","ETH/BTC"]
        summary=summarize_transfers(scoped,chain,asset,labels,as_of,start)
        if summary["count"]:
            emit(f"flows:{chain}:{asset}:{as_of.isoformat()}","Institutional flows","Exchange-labelled transfer summary",str(summary["totals"])+"; incomplete coverage; beneficial ownership unknown.",markets)
        history=[Decimal(t.raw_amount).scaleb(-t.decimals) for t in scoped if start-timedelta(days=30)<=t.event_at<start and t.observed_at<=start]
        if len(history)<30:continue
        center=median(history);mad=median(abs(x-center) for x in history)
        if mad<=0:continue
        for t in scoped:
            if not start<=t.event_at<=as_of:continue
            amount=Decimal(t.raw_amount).scaleb(-t.decimals)
            z=Decimal("0.6745")*(amount-center)/mad
            if z>=Decimal("3.5"):
                emit(f"transfer:{chain}:{t.tx_hash.lower()}:{t.index}","Whale activity","Large transfer anomaly",f"{amount} {asset}; robust score {z:.2f}; historical sample {len(history)}; ownership and intent unknown.",markets)
    for previous,current in supplies:
        change=supply_change(previous,current,as_of)
        if change["status"]!="RESEARCH_ONLY":continue
        emit(f"supply:{current.chain_id}:{current.contract.lower()}:{current.block}","Institutional flows","Chain-local stablecoin supply change",f"{current.asset}: {change['delta_tokens']} tokens; not global issuance or investor intent.",["EUR/USD"] if current.asset=="EURC" else ["ETH/USD","ETH/BTC"])
    return {"events":events,"coverage_verified":False,"signal":"WAIT"}

"""Transfer evidence from trusted ingestion; not proof of beneficial ownership."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import re
ADDRESS=re.compile(r"0x[0-9a-fA-F]{40}")
HASH=re.compile(r"0x[0-9a-fA-F]{64}")
@dataclass(frozen=True)
class Transfer:
    chain_id:int
    tx_hash:str
    index:int
    asset:str
    sender:str
    recipient:str
    raw_amount:int
    decimals:int
    event_at:datetime
    observed_at:datetime
    finalized:bool
    def __post_init__(self):
        if self.chain_id<1 or self.index<0 or not HASH.fullmatch(self.tx_hash) or not all(ADDRESS.fullmatch(a) for a in (self.sender,self.recipient)):raise ValueError("Invalid identity")
        if type(self.raw_amount) is not int or self.raw_amount<0 or not 0<=self.decimals<=36:raise ValueError("Invalid amount")
        if any(t.utcoffset() is None for t in (self.event_at,self.observed_at)) or self.event_at>self.observed_at:raise ValueError("Invalid chronology")

def summarize_transfers(transfers,chain_id,asset,labels,as_of,start):
    if any(t.utcoffset() is None for t in (as_of,start)) or start>=as_of:raise ValueError("Invalid window")
    seen={}; totals={k:Decimal(0) for k in ("exchange_inflow","exchange_outflow","exchange_to_exchange","unclassified")}
    for t in transfers:
        if t.chain_id!=chain_id or t.asset!=asset or not t.finalized or not start<=t.event_at<=t.observed_at<=as_of:continue
        key=(t.chain_id,t.tx_hash.lower(),t.index)
        if key in seen:
            if seen[key]!=t:raise ValueError("Conflicting transfer identity")
            continue
        seen[key]=t
        # Labels must be independently verified and known at observation time.
        def exchange(address):
            label=labels.get(address.lower())
            return bool(label and label.get("verified") is True and label.get("kind")=="EXCHANGE" and label["known_at"]<=t.observed_at)
        a,b=exchange(t.sender),exchange(t.recipient)
        category="exchange_to_exchange" if a and b else "exchange_outflow" if a else "exchange_inflow" if b else "unclassified"
        totals[category]+=Decimal(t.raw_amount).scaleb(-t.decimals)
    return {"status":"RESEARCH_ONLY","chain_id":chain_id,"asset":asset,"count":len(seen),"totals":{k:str(v) for k,v in totals.items()},"coverage_verified":False,"intent":None,"direction":None}

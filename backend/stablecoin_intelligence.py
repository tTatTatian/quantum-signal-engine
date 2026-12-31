"""Chain-local supply evidence, not global issuance or investment direction."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
ASSETS={"USDC":"USD","USDT":"USD","DAI":"USD","EURC":"EUR"}
@dataclass(frozen=True)
class Supply:
    asset:str
    chain_id:int
    contract:str
    block:int
    amount:Decimal
    observed_at:datetime
    finalized:bool
    def __post_init__(self):
        if self.asset not in ASSETS or self.chain_id<1 or self.block<0 or not self.contract:raise ValueError("Invalid identity")
        if not self.amount.is_finite() or self.amount<0 or self.observed_at.utcoffset() is None:raise ValueError("Invalid observation")
def supply_change(previous,current,as_of):
    if as_of.utcoffset() is None:raise ValueError("Invalid time")
    if (previous.asset,previous.chain_id,previous.contract.lower())!=(current.asset,current.chain_id,current.contract.lower()):raise ValueError("Incomparable supply")
    if not previous.finalized or not current.finalized or not previous.observed_at<=current.observed_at<=as_of or previous.block>=current.block:return {"status":"UNAVAILABLE"}
    delta=current.amount-previous.amount
    return {"status":"RESEARCH_ONLY","asset":current.asset,"chain_id":current.chain_id,"delta_tokens":str(delta),"fractional_change":str(delta/previous.amount) if previous.amount else None,"classification":"EXPANSION" if delta>0 else "CONTRACTION" if delta<0 else "UNCHANGED","scope":"CHAIN_CONTRACT_ONLY","global_issuance_verified":False,"direction":None}
def peg_evidence(asset,quote_currency,price):
    if asset not in ASSETS or quote_currency!=ASSETS[asset] or not price.is_finite() or price<=0:raise ValueError("Incomparable peg quote")
    return {"asset":asset,"quote_currency":quote_currency,"deviation_bps":str((price-Decimal(1))*10000),"status":"RESEARCH_ONLY","redemption_verified":False}

"""Independent research plans. No executable orders or calibrated predictions."""
from dataclasses import dataclass
from candles import bounds
from indicators import atr
from market_structure import confirmed_pivots

MARKETS=("EUR/USD","ETH/USD","ETH/BTC")
FRAMES=("M1","M5","M15","M30","H1","H4","D1","W1","MN")
@dataclass(frozen=True)
class StrategyConfig:
    left:int=3
    right:int=3
    lookback:int=60
    expiry_bars:int=5
    stop_atr:float=1.5
    zone_atr:float=.15

CONFIGS={(m,f):StrategyConfig(lookback=36 if f=="MN" else 60,expiry_bars=3 if f in ("W1","MN") else 5) for m in MARKETS for f in FRAMES}

def research_plans(market,frame,candles,as_of):
    cfg=CONFIGS[(market,frame)]
    if as_of.tzinfo is None:raise ValueError("Timezone required")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered or overlapping candles")
    if any((c.start,c.end)!=bounds(c.start,frame) for c in rows):raise ValueError("Wrong timeframe")
    if len(rows)<max(15,cfg.left+cfg.right+1):return {"status":"UNAVAILABLE","plans":[]}
    a=atr(rows)[-1]
    if a is None or a<=0:return {"status":"UNAVAILABLE","plans":[]}
    price=rows[-1].close
    pivots=confirmed_pivots(rows,cfg.left,cfg.right)
    lows=[p["price"] for p in pivots if p["pivot_index"]>=len(rows)-cfg.lookback and p["kind"]=="LOW" and p["price"]<price]
    highs=[p["price"] for p in pivots if p["pivot_index"]>=len(rows)-cfg.lookback and p["kind"]=="HIGH" and p["price"]>price]
    support=max(lows,default=None);resistance=min(highs,default=None)
    expiry=rows[-1].end
    for _ in range(cfg.expiry_bars):expiry=bounds(expiry,frame)[1]
    plans=[]
    def add(side,kind,level,trigger):
        if level is None:return
        d=1 if side=="BUY" else -1
        lo=level-a*cfg.zone_atr;hi=level+a*cfg.zone_atr
        worst=hi if d==1 else lo
        stop=level-d*a*cfg.stop_atr
        risk=abs(worst-stop)
        targets=[worst+d*risk*k for k in (1.5,2,3)]
        if min(lo,stop,*targets)<=0:return
        plans.append({"side":side,"type":kind,"entry_zone":[lo,hi],"reference_entry":level,"stop":stop,"exit_targets":targets,"risk_reward":[1.5,2,3],"risk_basis":"WORST_ZONE_ENTRY_BEFORE_COSTS","trigger":trigger,"status":"AWAITING_CONFIRMATION","confidence":None,"expires_at":expiry.isoformat()})
    for side,near,extreme,breakout in (("BUY",support,min(lows,default=None),resistance),("SELL",resistance,max(highs,default=None),support)):
        add(side,"EXTREME_PIVOT",extreme,"REVERSAL_CONFIRMATION")
        add(side,"PIVOT",near,"LEVEL_REJECTION")
        add(side,"MOMENTUM",breakout,"CLOSED_BREAKOUT_AND_MOMENTUM")
        add(side,"PULLBACK",near,"TREND_AND_REJECTION")
        add(side,"BREAKOUT",breakout,"CLOSED_BREAKOUT")
        add(side,"RETEST",breakout,"BREAKOUT_THEN_RETEST")
        add(side,"REVERSAL",near,"STRUCTURE_REVERSAL")
        add(side,"LIQUIDITY_SWEEP",near,"SWEEP_AND_RECLAIM")
        add(side,"CONTINUATION",breakout,"TREND_CONTINUATION")
    return {"market":market,"timeframe":frame,"status":"RESEARCH_ONLY","as_of":rows[-1].end.isoformat(),"observed_last_closed_low":rows[-1].low,"observed_last_closed_high":rows[-1].high,"plans":plans}

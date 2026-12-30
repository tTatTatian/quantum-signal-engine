"""Evaluate frozen research plans on later closed candles only."""
from datetime import datetime
from confluence import confluence
from market_structure import structure
from indicators import rsi
from oscillators import stochastic_engine,stoch_rsi_engine

def evaluate_plan(plan,candles,created_at,as_of):
    if created_at.tzinfo is None or as_of.tzinfo is None:raise ValueError("Timezone required")
    rows=[c for c in candles if c.end<=as_of]
    if any(a.end>b.start for a,b in zip(rows,rows[1:])):raise ValueError("Unordered candles")
    expiry=datetime.fromisoformat(plan["expires_at"])
    result=lambda status,reason,at=None:{"status":status,"reason":reason,"confirmed_at":at,"signal":"WAIT","confidence":None}
    if not rows:return result("WAIT","NO_DATA")
    d=1 if plan["side"]=="BUY" else -1
    level=plan["reference_entry"];lo,hi=plan["entry_zone"];kind=plan["type"]
    scores=confluence(rows);structures=structure(rows)
    closes=[c.close for c in rows];rs=rsi(closes);k,sd,_=stochastic_engine(rows);sk,ssd,_=stoch_rsi_engine(closes)
    broken=False
    for i,c in enumerate(rows):
        if c.start<created_at:continue
        if c.end>expiry:break
        if (d==1 and c.low<=plan["stop"]) or (d==-1 and c.high>=plan["stop"]):return result("INVALIDATED","STOP_TOUCHED_BEFORE_CONFIRMATION")
        s=scores[i]
        if i==0 or s is None:continue
        p=rows[i-1]
        touched=c.low<=hi and c.high>=lo
        reject=touched and d*(c.close-level)>0 and d*(c.close-c.open)>0
        cross=d*(p.close-level)<=0 and d*(c.close-level)>0
        sweep=(c.low<lo and c.close>level) if d==1 else (c.high>hi and c.close<level)
        trend=d*s["trend"]>0
        momentum=d*s["momentum"]>=1/3
        osc=all(v is not None for v in (rs[i],rs[i-1],k[i],sd[i],sk[i],ssd[i])) and d*(rs[i]-rs[i-1])>0 and d*(k[i]-sd[i])>0 and d*(sk[i]-ssd[i])>0
        reversal=d*s["reversal"]>0 or osc
        change=structures[i]["event"]==("CHOCH_UP" if d==1 else "CHOCH_DOWN")
        rules={"EXTREME_PIVOT":reject and reversal,"PIVOT":reject,"MOMENTUM":cross and momentum and osc,"PULLBACK":trend and reject and momentum,"BREAKOUT":cross,"RETEST":broken and reject,"REVERSAL":change and reversal,"LIQUIDITY_SWEEP":sweep and reversal,"CONTINUATION":trend and cross and momentum}
        if kind not in rules:raise ValueError("Unknown strategy")
        if rules[kind]:
            return {**result("RESEARCH_CONFIRMED",kind,c.end.isoformat()),"research_direction":plan["side"],"confirmation_price":c.close,"entry_zone_reached":touched}
        broken=(broken or cross) and d*(c.close-level)>0
    return result("EXPIRED" if as_of>=expiry else "WAIT","NO_CONFIRMED_TRIGGER")

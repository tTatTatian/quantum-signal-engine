"""Group correlated evidence; research scenarios, never calibrated confidence."""
from math import isfinite
from indicators import ema,macd,rsi
from advanced_indicators import dmi,supertrend,hma
from oscillators import stochastic_engine,stoch_rsi_engine
from market_structure import structure
from market_intelligence import regime,liquidity_sweeps,ichimoku
from cycle_intelligence import cycle_phases,volume_divergence
from smart_pivots import smart_pivot_events
from pivot_forecast import forecast

def combine(groups,weights,minimum_coverage=.75):
    if any(not isfinite(w) or w<0 for w in weights.values()) or sum(weights.values())<=0:raise ValueError("Invalid weights")
    valid={k:v for k,v in groups.items() if k in weights and v is not None}
    if any(not isfinite(v) or abs(v)>1 for v in valid.values()):raise ValueError("Invalid evidence")
    total=sum(weights.values());covered=sum(weights[k] for k in valid)
    coverage=covered/total
    score=sum(weights[k]*v for k,v in valid.items())/covered if covered else 0
    conflict=any(v>=.5 for v in valid.values()) and any(v<=-.5 for v in valid.values())
    direction="WAIT" if coverage<minimum_coverage or conflict or abs(score)<.4 else "BULLISH" if score>0 else "BEARISH"
    return {"scenario":direction,"score":score,"coverage":coverage,"conflict":conflict,"groups":groups,"confidence":None,"status":"RESEARCH_ONLY","signal":"WAIT"}

def combined_snapshot(candles,volume_kind="unknown",horizon=10):
    if len(candles)<60:return {"status":"UNAVAILABLE","signal":"WAIT"}
    sign=lambda x:1 if x>0 else -1 if x<0 else 0
    mean=lambda x:sum(x)/len(x)
    close=[c.close for c in candles];c=close[-1]
    fast=ema(close,20)[-1];slow=ema(close,50)[-1]
    p,m,adx=dmi(candles);st=supertrend(candles)[-1];h=hma(close)
    cloud=ichimoku(candles)[-1]
    trend=mean([sign(fast-slow),sign(p[-1]-m[-1]),st[0],sign(h[-1]-h[-2]),sign(cloud["tenkan"]-cloud["kijun"])])
    rs=rsi(close);k,d,_=stochastic_engine(candles);sk,sd,_=stoch_rsi_engine(close);_,_,hist=macd(close)
    momentum=mean([sign(rs[-1]-50),sign(k[-1]-d[-1]),sign(sk[-1]-sd[-1]),sign(hist[-1])])
    s=structure(candles)[-1];sweep=liquidity_sweeps(candles)[-1];cycle=cycle_phases(candles)[-1]
    structural=mean([s["trend"],int(sweep["bullish"])-int(sweep["bearish"]),int(cycle["spring"])-int(cycle["upthrust"])])
    zones={}
    for e in smart_pivot_events(candles):
        side=e["zone"]["side"]
        if e["event"]=="CREATED":zones[side]=e["zone"]
        else:zones.pop(side,None)
    volume=None
    if volume_kind=="traded" and all(x.volume is not None for x in candles[-20:]):
        v=volume_divergence(candles,volume_kind)
        recent=[x for x in v if x["confirmed_index"]>=len(candles)-5]
        volume=mean([1 if x["signal"].startswith("BULLISH") else -1 for x in recent]) if recent else 0
    pred=forecast(candles,horizon=horizon)
    predictive=None
    if pred["status"]=="RESEARCH_ONLY":
        up=max(0,pred["high_quantiles"][1]-c);down=max(0,c-pred["low_quantiles"][1])
        predictive=(up-down)/(up+down) if up+down else 0
    context=regime(candles)[-1]
    weights={"trend":.30,"momentum":.20,"structure":.25,"volume":.10,"forecast":.15}
    if context["trend_regime"]=="RANGING":weights={"trend":.15,"momentum":.20,"structure":.35,"volume":.10,"forecast":.20}
    result=combine({"trend":trend,"momentum":momentum,"structure":structural,"volume":volume,"forecast":predictive},weights)
    return {**result,"regime":context,"weights":weights,"smart_zones":zones,"forecast":pred}

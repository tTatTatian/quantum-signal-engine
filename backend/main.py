from fastapi import FastAPI

app = FastAPI(title="Quantum Signal Engine", version="0.1.0")
MARKETS = ("EUR/USD", "ETH/USD", "ETH/BTC")
TIMEFRAMES = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "read-only", "market_data_ready": False}

@app.get("/signals")
def signals():
    return [{"market": m, "timeframe": t, "status": "UNAVAILABLE", "reason": "Market data and strategy validation pending"} for m in MARKETS for t in TIMEFRAMES]

from fastapi import HTTPException
from data_service import get_candles

@app.get("/candles")
def candles(market: str, timeframe: str, history: bool=False):
    if market not in MARKETS or timeframe not in TIMEFRAMES:
        raise HTTPException(status_code=400, detail="Unsupported market or timeframe")
    try:
        rows,status=get_candles(market,timeframe)
    except Exception:
        raise HTTPException(status_code=503,detail="Market data unavailable")
    from indicators import rsi
    from oscillators import stochastic_engine, stoch_rsi_engine
    from smart_pivots import smart_pivot_events
    close=[c.close for c in rows]
    k,d,_=stochastic_engine(rows)
    sk,sd,_=stoch_rsi_engine(close)
    active={}
    markers=[]
    for event in smart_pivot_events(rows):
        z=event["zone"]
        i=event["index"]
        if 0<=i<len(rows):markers.append({"timestamp":rows[i].end.isoformat(),"price":rows[i].close,"side":z["side"],"event":event["event"]})
        if event["event"]=="CREATED":active[z["side"]]=z
        else:active.pop(z["side"],None)
    from strategy_engine import research_plans
    from pivot_forecast import forecast
    from datetime import datetime,timezone
    plans=research_plans(market,timeframe,rows,datetime.now(timezone.utc))
    prediction=forecast(rows,horizon=3 if timeframe=="MN" else 5 if timeframe=="W1" else 10)
    from combined_intelligence import combined_snapshot
    try:
        combined=combined_snapshot(rows,volume_kind="unknown",horizon=3 if timeframe=="MN" else 5 if timeframe=="W1" else 10)
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):
        combined={"status":"UNAVAILABLE","signal":"WAIT","reason":"Analytical computation failed"}
    combined={**combined,"external_status":"NOT_CONNECTED","signal":"WAIT","confidence":None}
    from combined_intelligence import combined_snapshot
    try:
        combined=combined_snapshot(rows,volume_kind="unknown",horizon=3 if timeframe=="MN" else 5 if timeframe=="W1" else 10)
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):
        combined={"status":"UNAVAILABLE","signal":"WAIT","reason":"Analytical computation failed"}
    combined["external_status"]="NOT_CONNECTED"
    combined["signal"]="WAIT"
    historical={"status":"NOT_REQUESTED","markers":[]}
    if history:
        try:
            from history_markers import markers as replay_markers
            historical=replay_markers(market,timeframe,rows,datetime.now(timezone.utc))
        except Exception:
            historical={"status":"UNAVAILABLE","markers":[]}
    return {"market":market,"timeframe":timeframe,"status":status,"candles":rows,"analytics":{"status":"RESEARCH_ONLY","rsi":rsi(close),"stochastic_k":k,"stochastic_d":d,"stoch_rsi_k":sk,"stoch_rsi_d":sd,"pivots":list(active.values()),"pivot_markers":markers,"historical":historical,"plans":plans["plans"],"forecast":prediction,"combined":combined,"combined":combined}}

from research_api import router as research_router
app.include_router(research_router)

from intelligence_api import router as intelligence_router
app.include_router(intelligence_router)

from validation_api import router as validation_router
app.include_router(validation_router)

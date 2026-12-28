from fastapi import FastAPI

app = FastAPI(title="Quantum Signal Engine", version="0.1.0")
MARKETS = ("EUR/USD", "ETH/USD", "ETH/BTC")
TIMEFRAMES = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN1")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "read-only", "market_data_ready": False}

@app.get("/signals")
def signals():
    return [{"market": m, "timeframe": t, "status": "UNAVAILABLE", "reason": "Market data and strategy validation pending"} for m in MARKETS for t in TIMEFRAMES]

from fastapi import HTTPException
from data_service import get_candles

@app.get("/candles")
def candles(market: str, timeframe: str):
    if market not in MARKETS or timeframe not in TIMEFRAMES:
        raise HTTPException(status_code=400, detail="Unsupported market or timeframe")
    try:
        rows,status=get_candles(market,timeframe)
    except Exception:
        raise HTTPException(status_code=503,detail="Market data unavailable")
    return {"market":market,"timeframe":timeframe,"status":status,"candles":rows}

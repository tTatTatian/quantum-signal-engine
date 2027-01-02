"""Expose offline research reports without executing expensive backtests."""
import json,os
from pathlib import Path
from fastapi import APIRouter,HTTPException
from strategy_engine import MARKETS,FRAMES
router=APIRouter()
@router.get("/validation")
def validation(market:str,timeframe:str):
    if market not in MARKETS or timeframe not in FRAMES:
        raise HTTPException(400,"Unsupported scope")
    unavailable=dict(market=market,timeframe=timeframe,status="UNAVAILABLE",reports=[],signal="WAIT",promotion_allowed=False)
    path=os.environ.get("QSE_BACKTEST_REPORT")
    if not path:return unavailable
    try:
        with Path(path).open("rb") as f:raw=f.read(10_000_001)
        if len(raw)>10_000_000:return unavailable
        data=json.loads(raw,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        matches=[r for r in data["reports"] if r.get("market")==market and r.get("timeframe")==timeframe]
        if len(matches)!=1:return unavailable
        row=matches[0];advanced=row.get("advanced",{})
        reports=[r for r in advanced.get("reports",[]) if r.get("market")==market and r.get("timeframe")==timeframe and r.get("promotion_allowed") is False and r.get("signal")=="WAIT"]
        return dict(**{k:v for k,v in unavailable.items() if k not in ("status","reports")},status="RESEARCH_ONLY" if reports else "UNAVAILABLE",reports=reports,provider=row.get("provider"),report_freshness_verified=False)
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return unavailable

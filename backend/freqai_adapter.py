"""Offline research integration contract. Never starts a trading process."""
from importlib.metadata import version,PackageNotFoundError
PAIRS={"ETH/USD":"ETH/USD","ETH/BTC":"ETH/BTC"}
FRAMES={"M1":"1m","M5":"5m","M15":"15m","M30":"30m","H1":"1h","H4":"4h","D1":"1d","W1":"1w","MN":"1M"}
def runtime():
    try:v=version("freqtrade")
    except PackageNotFoundError:v=None
    return {"freqtrade_version":v,"installed":v is not None,"freqai_verified":False,"execution_enabled":False}
def research_scope(market,frame,exchange_pairs,exchange_frames):
    if frame not in FRAMES:raise ValueError("Unknown timeframe")
    if market=="EUR/USD":return {"status":"FOREX_ADAPTER","execution_enabled":False}
    if market not in PAIRS:raise ValueError("Unknown market")
    pair=PAIRS[market];tf=FRAMES[frame]
    reasons=[]
    if pair not in exchange_pairs:reasons.append("EXACT_PAIR_UNAVAILABLE")
    if tf not in exchange_frames:reasons.append("TIMEFRAME_UNAVAILABLE")
    if frame=="MN":reasons.append("CALENDAR_MONTH_ALIGNMENT_UNVERIFIED")
    return {"status":"UNAVAILABLE" if reasons else "OFFLINE_RESEARCH_CANDIDATE","pair":pair,"timeframe":tf,"reasons":reasons,"execution_enabled":False,"training_authorized":False}

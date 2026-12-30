"""Read-only external feed adapters; no credentials in frontend."""
import os,json
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from hashlib import sha256

def calendar_snapshot():
    key=os.environ.get("TRADING_ECONOMICS_API_KEY")
    if not key:return {"status":"NOT_CONFIGURED","events":[]}
    req=Request("https://api.tradingeconomics.com/calendar",headers={"Authorization":key,"Accept":"application/json"})
    try:
        with urlopen(req,timeout=15) as response:
            raw=response.read(4000001)
        if len(raw)>4000000:raise ValueError("Response too large")
        rows=json.loads(raw)
        if not isinstance(rows,list) or any(not isinstance(x,dict) for x in rows):raise ValueError("Invalid response")
    except Exception:return {"status":"UNAVAILABLE","events":[]}
    observed=datetime.now(timezone.utc).isoformat()
    return {"status":"OBSERVED","observed_at":observed,"events":[{"source":"Trading Economics","observed_at":observed,"payload":x,"version":sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()} for x in rows]}

def liquidity_change(previous,current):
    """Comparable snapshots only; caller must verify venue, pair and depth band."""
    from math import isfinite
    if not all(isfinite(x) and x>=0 for x in (previous,current)) or previous==0:return None
    return {"fractional_change":current/previous-1,"interpretation":"OBSERVED_DEPTH_CHANGE","intent":None}

def external_gate(feeds,required=("calendar","news","liquidity")):
    missing=[k for k in required if feeds.get(k)!="FRESH_VERIFIED"]
    return {"status":"WAIT" if missing else "READY_FOR_RESEARCH","missing":missing,"confidence":None}

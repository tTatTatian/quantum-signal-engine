"""OANDA read-only candle adapter. Requires a user-provided data account token."""
import os,json
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from datetime import datetime,timezone
from candles import Candle,bounds

FRAMES={"M1":"M1","M5":"M5","M15":"M15","M30":"M30","H1":"H1","H4":"H4","D1":"D","W1":"W","MN1":"M"}

def fetch_forex(market,frame):
    if market!="EUR/USD" or frame not in FRAMES: raise ValueError("Unsupported route")
    token=os.environ.get("OANDA_DATA_TOKEN")
    if not token: raise RuntimeError("Forex data credentials not configured")
    query=urlencode({"granularity":FRAMES[frame],"count":500,"price":"M","dailyAlignment":0,"alignmentTimezone":"UTC","weeklyAlignment":"Monday"})
    req=Request("https://api-fxpractice.oanda.com/v3/instruments/EUR_USD/candles?"+query,headers={"Authorization":"Bearer "+token})
    with urlopen(req,timeout=15) as response: data=json.load(response)
    result=[]
    for row in data["candles"]:
        if not row["complete"]: continue
        start=datetime.fromisoformat(row["time"].replace("Z","+00:00"))
        a,end=bounds(start,frame)
        if a!=start or end>datetime.now(timezone.utc): continue
        m=row["mid"]
        result.append(Candle(start,end,*[float(m[k]) for k in ("o","h","l","c")],None))
    if any(a.start>=b.start for a,b in zip(result,result[1:])): raise RuntimeError("Unordered candles")
    return result

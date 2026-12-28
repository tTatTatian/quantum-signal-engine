"""Read-only public Kraken OHLC adapter; Forex provider intentionally unconfigured."""
import json
from urllib.request import urlopen
from urllib.parse import urlencode
from datetime import datetime, timedelta, timezone
from candles import Candle

PAIRS={"ETH/USD":"ETHUSD","ETH/BTC":"ETHXBT"}
INTERVALS={"M1":1,"M5":5,"M15":15,"M30":30,"H1":60,"H4":240,"D1":1440,"W1":10080}

def fetch_kraken(market,frame,as_of=None):
    if market not in PAIRS or frame not in INTERVALS:
        raise ValueError("Unsupported provider route")
    now=datetime.now(timezone.utc)
    as_of=min(as_of,now) if as_of else now
    interval=INTERVALS[frame]
    url="https://api.kraken.com/0/public/OHLC?"+urlencode({"pair":PAIRS[market],"interval":interval})
    with urlopen(url,timeout=15) as response:
        data=json.load(response)
    if data.get("error"): raise RuntimeError("Provider returned error")
    series=[v for k,v in data["result"].items() if k!="last"]
    if len(series)!=1: raise RuntimeError("Unexpected provider response")
    result=[]
    for row in series[0][:-1]:
        start=datetime.fromtimestamp(int(row[0]),timezone.utc)
        end=start+timedelta(minutes=interval)
        if end<=as_of:
            result.append(Candle(start,end,*map(float,row[1:5]),float(row[6])))
    if any(a.start>=b.start for a,b in zip(result,result[1:])):
        raise RuntimeError("Unordered or duplicate provider candles")
    return result

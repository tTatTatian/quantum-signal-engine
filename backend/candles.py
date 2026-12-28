from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite

UTC = timezone.utc
MINUTES = {"M1":1,"M5":5,"M15":15,"M30":30,"H1":60,"H4":240,"D1":1440}

def bounds(t: datetime, frame: str):
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("Timezone required")
    t = t.astimezone(UTC)
    if frame in MINUTES:
        seconds = MINUTES[frame]*60
        start = datetime.fromtimestamp(int(t.timestamp()//seconds)*seconds, UTC)
        return start, start+timedelta(seconds=seconds)
    if frame == "W1":
        start = (t-timedelta(days=t.weekday())).replace(hour=0,minute=0,second=0,microsecond=0)
        return start,start+timedelta(days=7)
    if frame == "MN1":
        start=t.replace(day=1,hour=0,minute=0,second=0,microsecond=0)
        return start, start.replace(year=start.year+(start.month==12),month=start.month%12+1)
    raise ValueError("Unsupported timeframe")

@dataclass(frozen=True)
class Candle:
    start: datetime
    end: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float | None = None
    def __post_init__(self):
        if self.start.tzinfo is None or self.end.tzinfo is None or self.start>=self.end:
            raise ValueError("Invalid interval")
        if not all(isfinite(x) and x>0 for x in (self.open,self.high,self.low,self.close)):
            raise ValueError("Invalid price")
        if self.low>min(self.open,self.close) or self.high<max(self.open,self.close):
            raise ValueError("Invalid OHLC")
        if self.volume is not None and (not isfinite(self.volume) or self.volume<0):
            raise ValueError("Invalid volume")

def aggregate(rows, frame, as_of):
    """Strict contiguous coverage; gaps (including FX closures) are rejected until a session calendar is integrated."""
    if as_of.tzinfo is None: raise ValueError("Timezone required")
    groups={}
    seen=set()
    for c in sorted(rows,key=lambda x:x.start):
        if c.start in seen: raise ValueError("Duplicate candle")
        seen.add(c.start)
        if c.end>as_of: continue
        start,end=bounds(c.start,frame)
        if c.end>end: raise ValueError("Source candle crosses bucket")
        groups.setdefault((start,end),[]).append(c)
    result=[]
    for (start,end),g in groups.items():
        if end>as_of or g[0].start!=start or g[-1].end!=end: continue
        if any(a.end!=b.start for a,b in zip(g,g[1:])): continue
        result.append(Candle(start,end,g[0].open,max(c.high for c in g),min(c.low for c in g),g[-1].close,sum(c.volume for c in g) if all(c.volume is not None for c in g) else None))
    return result

"""Read local Kraken OHLCVT ZIP exports without extracting archive paths."""
import csv,io,zipfile,re,hashlib
from datetime import datetime,timezone
from pathlib import Path
from candles import Candle,bounds,aggregate
PAIRS={"ETH/USD":("ETHUSD","XETHZUSD"),"ETH/BTC":("ETHXBT","XETHXXBT")}
INTERVALS={"M1":1,"M5":5,"M15":15,"M30":30,"H1":60,"H4":240,"D1":1440}
def load(path,market,frame,as_of):
    if market not in PAIRS or frame not in (*INTERVALS,"W1","MN") or as_of.utcoffset() is None:raise ValueError("Invalid scope")
    source="D1" if frame in ("W1","MN") else frame
    names={f"{p}_{INTERVALS[source]}.csv" for p in PAIRS[market]}
    path=Path(path)
    if path.stat().st_size>4_000_000_000:raise ValueError("Archive budget exceeded")
    with zipfile.ZipFile(path) as z:
        matches=[i for i in z.infolist() if i.filename.rsplit("/",1)[-1].upper() in {n.upper() for n in names}]
        if len(matches)!=1:raise ValueError("Missing or ambiguous archive member")
        member=matches[0]
        if member.file_size>150_000_000:raise ValueError("Member budget exceeded")
        rows=[];gaps=0
        with z.open(member) as raw:
            for r in csv.reader(io.TextIOWrapper(raw,encoding="utf-8-sig")):
                if len(r)!=7:raise ValueError("Invalid OHLCVT row")
                t=datetime.fromtimestamp(int(r[0]),timezone.utc);a,b=bounds(t,source)
                if t!=a:raise ValueError("Misaligned candle")
                if b>as_of:continue
                c=Candle(a,b,*map(float,r[1:6]))
                if rows and rows[-1].end>a:raise ValueError("Overlapping candles")
                if rows and rows[-1].end!=a:gaps+=1
                rows.append(c)
                if len(rows)>2_000_000:raise ValueError("Row budget exceeded")
        if source!=frame:rows=aggregate(rows,frame,as_of)
        return {"candles":rows,"market":market,"timeframe":frame,"member":member.filename,"source_gaps":gaps,"source_identity_verified":False,"training_authorized":False}

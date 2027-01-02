"""Import provider-exported OHLCV without inventing missing candles."""
import csv, hashlib, json
from datetime import datetime,timezone
from pathlib import Path
from candles import Candle,bounds
from strategy_engine import MARKETS,FRAMES
def acquire(path,provider,market,frame,as_of):
    if market not in MARKETS or frame not in FRAMES or not provider or as_of.utcoffset() is None:raise ValueError("Invalid scope")
    path=Path(path)
    if path.stat().st_size>100_000_000:raise ValueError("File exceeds budget")
    digest=hashlib.sha256();rows=[];gaps=[];excluded=0
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(65536),b""):digest.update(chunk)
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if not {"start","open","high","low","close"}.issubset(reader.fieldnames or []):raise ValueError("Missing CSV columns")
        previous=None
        for r in reader:
            t=datetime.fromisoformat(r["start"])
            if t.utcoffset() is None:raise ValueError("Timezone required")
            t=t.astimezone(timezone.utc);a,b=bounds(t,frame)
            if t!=a:raise ValueError("Misaligned candle")
            if previous is not None and t<previous:raise ValueError("Duplicate or unordered candle")
            if b>as_of:excluded+=1;previous=b;continue
            c=Candle(a,b,*[float(r[k]) for k in ("open","high","low","close")],float(r["volume"]) if r.get("volume") else None)
            if rows and rows[-1].end!=a:gaps.append((rows[-1].end.isoformat(),a.isoformat()))
            rows.append(c);previous=b
            if len(rows)>500000:raise ValueError("Row budget exceeded")
    manifest=dict(provider=provider,market=market,timeframe=frame,sha256=digest.hexdigest(),as_of=as_of.isoformat(),rows=len(rows),first=rows[0].start.isoformat() if rows else None,last=rows[-1].end.isoformat() if rows else None,gap_count=len(gaps),excluded_open_or_future=excluded,source_identity_verified=False,session_calendar_verified=False,training_authorized=False)
    return {"manifest":manifest,"candles":rows,"gaps":gaps}

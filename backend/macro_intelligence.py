"""Point-in-time macro context. No directional prediction from event importance."""
from datetime import datetime,timezone,timedelta
from math import isfinite
from event_intelligence import Event,event_context

WINDOWS={"M1":15,"M5":30,"M15":60,"M30":120,"H1":240,"H4":720,"D1":1440,"W1":10080,"MN":44640}
def timestamp(value):
    t=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)

def numeric(value):
    # Do not silently interpret percent, currency or magnitude suffixes.
    try:
        n=float(value)
        return n if isfinite(n) else None
    except (ValueError,TypeError):return None

def normalize(snapshot):
    events=[]
    for row in snapshot.get("events",[]):
        p=row.get("payload",{})
        country=str(p.get("Country","")).casefold()
        currency=str(p.get("Currency","")).upper()
        usd=country=="united states" or currency=="USD"
        eur=country in ("euro area","european union","germany","france","italy","spain") or currency=="EUR"
        markets=("EUR/USD","ETH/USD","ETH/BTC") if usd else ("EUR/USD",) if eur else ()
        if not markets:continue
        try:
            event=Event(str(p["CalendarId"]),str(row["source"]),timestamp(row["observed_at"]),timestamp(p["Date"]),str(p.get("Category") or p.get("Event") or "Economic release"),markets,int(p["Importance"]),numeric(p.get("Actual")),numeric(p.get("Forecast")))
        except (ValueError,TypeError,KeyError):continue
        events.append(event)
    return events

def macro_context(snapshot,market,frame,as_of):
    if frame not in WINDOWS:raise ValueError("Unsupported timeframe")
    if snapshot.get("status")!="OBSERVED":return {"status":snapshot.get("status","UNAVAILABLE"),"events":[],"signal":"WAIT","coverage_verified":False}
    result=event_context(normalize(snapshot),market,as_of,WINDOWS[frame])
    result.update({"signal":"WAIT","window_minutes":WINDOWS[frame],"source_status":"OBSERVED","direction":None,"coverage_verified":False})
    return result

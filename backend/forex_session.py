from datetime import datetime
from zoneinfo import ZoneInfo
NY=ZoneInfo("America/New_York")
def regular_fx_open(t: datetime):
    """Indicative regular FX week; holidays and broker-specific breaks not covered."""
    if t.tzinfo is None: raise ValueError("Timezone required")
    local=t.astimezone(NY)
    day=local.weekday()
    return day<4 or (day==4 and local.hour<17) or (day==6 and local.hour>=17)

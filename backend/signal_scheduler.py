"""Single-worker scheduler with persistent latest snapshots; no trading."""
import json,sqlite3
from datetime import datetime,timezone,timedelta
from threading import Event
from candles import bounds
from strategy_engine import MARKETS,FRAMES
from signal_batch import batch
class Scheduler:
    def __init__(self,path,runner=batch,registry_path=None):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS research_latest (market TEXT, frame TEXT, due TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(market,frame))")
        self.db.commit();self.runner=runner;self.registry_path=registry_path
    def tick(self,now=None):
        now=now or datetime.now(timezone.utc)
        if now.utcoffset() is None:raise ValueError("Timezone required")
        now=now.astimezone(timezone.utc)
        due={(m,f) for m in MARKETS for f in FRAMES}
        for m,f,t in self.db.execute("SELECT market,frame,due FROM research_latest"):
            if datetime.fromisoformat(t)>now:due.discard((m,f))
        if not due:return 0
        rows=self.runner(scopes=due,registry_path=self.registry_path) if self.registry_path is not None else self.runner(scopes=due)
        seen=set()
        with self.db:
            for row in rows:
                m,f=row["market"],row["timeframe"]
                if (m,f) not in due or (m,f) in seen or row.get("signal")!="WAIT" or row.get("operational_authorized") is not False:raise ValueError("Invalid research snapshot")
                seen.add((m,f))
                next_due=bounds(now,f)[1]+timedelta(seconds=10) if row["status"]=="RESEARCH_ONLY" else now+timedelta(seconds=120)
                self.db.execute("INSERT OR REPLACE INTO research_latest VALUES (?,?,?,?)",(m,f,next_due.isoformat(),json.dumps({**row,"scheduled_at":now.isoformat()},default=lambda x:x.isoformat(),allow_nan=False)))
            if seen!=due:raise ValueError("Missing scope results")
        return len(seen)
    def latest(self):
        return [json.loads(r[0]) for r in self.db.execute("SELECT payload FROM research_latest ORDER BY market,frame")]
    def run(self,stop:Event):
        while not stop.is_set():
            self.tick()
            stop.wait(10)
    def close(self):self.db.close()

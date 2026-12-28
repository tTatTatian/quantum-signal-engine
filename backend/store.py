import sqlite3
from datetime import datetime
from candles import Candle
class CandleStore:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS candles (provider TEXT, market TEXT, frame TEXT, start TEXT, end TEXT, o REAL, h REAL, l REAL, c REAL, v REAL, PRIMARY KEY(provider,market,frame,start))")
    def put(self,provider,market,frame,rows):
        with self.db:
            self.db.executemany("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(provider,market,frame,start) DO NOTHING",[(provider,market,frame,c.start.isoformat(),c.end.isoformat(),c.open,c.high,c.low,c.close,c.volume) for c in rows])
    def get(self,provider,market,frame,limit=720):
        if not 1<=limit<=10000: raise ValueError("Invalid limit")
        rows=self.db.execute("SELECT start,end,o,h,l,c,v FROM candles WHERE provider=? AND market=? AND frame=? ORDER BY start DESC LIMIT ?",(provider,market,frame,limit)).fetchall()
        return [Candle(datetime.fromisoformat(a),datetime.fromisoformat(b),o,h,l,c,v) for a,b,o,h,l,c,v in reversed(rows)]
    def close(self): self.db.close()

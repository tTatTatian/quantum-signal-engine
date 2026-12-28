from time import monotonic,sleep
from threading import Lock
from urllib.error import URLError,HTTPError
class CachedProvider:
    def __init__(self,fetch,ttl=60,min_interval=2):
        self.fetch=fetch
        self.ttl=ttl
        self.min_interval=min_interval
        self.cache={}
        self.last=-float("inf")
        self.lock=Lock()
    def get(self,market,frame):
        key=(market,frame)
        with self.lock:
            now=monotonic()
            if key in self.cache and now-self.cache[key][0]<self.ttl:
                return list(self.cache[key][1])
            for attempt in range(3):
                sleep(max(0,self.min_interval-(monotonic()-self.last)))
                self.last=monotonic()
                try:
                    rows=tuple(self.fetch(market,frame))
                    if not rows: raise ValueError("Empty provider response")
                    self.cache[key]=(monotonic(),rows)
                    return list(rows)
                except (URLError,TimeoutError) as exc:
                    if isinstance(exc,HTTPError) and exc.code not in (429,500,502,503,504): raise
                    if attempt==2: raise
                    sleep(2**attempt)

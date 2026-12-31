"""Read-only RSS headline ingestion; provider availability and terms require verification."""
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from news_intelligence import snapshot
from threading import Lock
from time import monotonic
SOURCES={"CoinDesk":"https://www.coindesk.com/arc/outboundfeeds/rss/","Federal Reserve":"https://www.federalreserve.gov/feeds/press_all.xml"}
_lock=Lock()
_cache={}
def parse_rss(raw,source,observed_at):
    if observed_at.utcoffset() is None or len(raw)>2000000:raise ValueError("Invalid input")
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():raise ValueError("Unsafe XML")
    root=ET.fromstring(raw)
    if root.tag!="rss" or root.find("channel") is None:raise ValueError("Unexpected feed")
    records=[]
    for item in root.findall("./channel/item")[:200]:
        try:
            title=(item.findtext("title") or "").strip()
            link=(item.findtext("link") or "").strip()
            published=parsedate_to_datetime(item.findtext("pubDate"))
            if not title or urlparse(link).scheme!="https" or published.utcoffset() is None or published>observed_at:continue
            records.append({"headline":title,"source":source,"url":link,"published_at":published.isoformat(),"observed_at":observed_at.isoformat()})
        except (ValueError,TypeError,AttributeError):continue
    return records
def fetch_news(source):
    if source not in SOURCES:return {"status":"NOT_SUPPORTED","records":[]}
    with _lock:
        cached=_cache.get(source)
        if cached and monotonic()-cached[0]<300:return cached[1]
        try:
            req=Request(SOURCES[source],headers={"User-Agent":"QuantumSignalEngine/0.1","Accept":"application/rss+xml, application/xml"})
            with urlopen(req,timeout=10) as response:raw=response.read(2000001)
            observed=datetime.now(timezone.utc)
            records=parse_rss(raw,source,observed)
            result={"status":"OBSERVED" if records else "EMPTY","source":source,"records":records,"observed_at":observed.isoformat(),"coverage_verified":False}
        except Exception:result={"status":"UNAVAILABLE","source":source,"records":[]}
        _cache[source]=(monotonic(),result)
        return result

"""Experimental Dukascopy daily M1 bid archive adapter; source format requires live verification."""
import lzma,struct
from datetime import datetime,timezone,timedelta
from urllib.request import urlopen,Request
from candles import Candle
def parse(raw,day):
    if day.utcoffset()!=timedelta(0) or day.hour or day.minute or day.second or day.microsecond:raise ValueError("UTC midnight required")
    decoder=lzma.LZMADecompressor()
    data=decoder.decompress(raw,max_length=1440*24+1)
    if not decoder.eof or decoder.unused_data or len(data)%24 or len(data)>1440*24:raise ValueError("Invalid archive")
    rows=[]
    for seconds,o,c,l,h,v in struct.iter_unpack(">5If",data):
        if seconds>=86400 or seconds%60:raise ValueError("Invalid offset")
        t=day+timedelta(seconds=seconds)
        row=Candle(t,t+timedelta(minutes=1),o/100000,h/100000,l/100000,c/100000,None)
        if rows and rows[-1].start>=t:raise ValueError("Unordered archive")
        rows.append(row)
    return rows
def fetch_day(day):
    if day+timedelta(days=1)>datetime.now(timezone.utc):raise ValueError("Incomplete day")
    url=f"https://datafeed.dukascopy.com/datafeed/EURUSD/{day.year:04d}/{day.month-1:02d}/{day.day:02d}/BID_candles_min_1.bi5"
    with urlopen(Request(url,headers={"User-Agent":"QSE-research/1"}),timeout=20) as response:
        raw=response.read(2_000_001)
    if len(raw)>2_000_000:raise ValueError("Download budget exceeded")
    return parse(raw,day)

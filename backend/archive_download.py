"""Explicit operator-approved archive source; no arbitrary redirect or credentials."""
import argparse,hashlib,os,re,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import build_opener,HTTPRedirectHandler,Request
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def download(url,expected,output,max_bytes=4_000_000_000):
    u=urlsplit(url)
    if u.scheme!="https" or not u.hostname or u.username or u.password or u.fragment or u.port not in (None,443):raise ValueError("Invalid source")
    if not re.fullmatch(r"[0-9a-fA-F]{64}",expected):raise ValueError("Expected SHA256 required")
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    h=hashlib.sha256();total=0;tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as f:
            tmp=f.name
            with build_opener(NoRedirect()).open(Request(url,headers={"User-Agent":"QSE-research/1"}),timeout=60) as response:
                for chunk in iter(lambda:response.read(1024*1024),b""):
                    total+=len(chunk)
                    if total>max_bytes:raise ValueError("Archive budget exceeded")
                    h.update(chunk);f.write(chunk)
        if h.hexdigest()!=expected.lower():raise ValueError("Archive digest mismatch")
        os.replace(tmp,output);tmp=None
        return total
    finally:
        if tmp:Path(tmp).unlink(missing_ok=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output");a=p.parse_args()
    print(download(os.environ["QSE_ARCHIVE_URL"],os.environ["QSE_ARCHIVE_SHA256"],a.output))

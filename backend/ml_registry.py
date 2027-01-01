"""Content-addressed research artifacts; no production activation."""
import json,hashlib,re,os,tempfile
from pathlib import Path
from math import isfinite
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def save(root,scope,dataset_id,features,model,metrics):
    if not re.fullmatch(r"[0-9a-f]{64}",dataset_id):raise ValueError("Invalid dataset identifier")
    d=len(features)
    if not d or len(set(features))!=d or any(len(model[k])!=d for k in ("weights","mean","scale")) or any(not isfinite(v) or v<=0 for v in model["scale"]):raise ValueError("Invalid schema")
    artifact={"schema_version":1,"algorithm":"LOGISTIC_BASELINE","scope":scope,"dataset_id":dataset_id,"features":list(features),"model":model,"metrics":metrics,"promotion_allowed":False}
    data=canonical(artifact);key=hashlib.sha256(data).hexdigest()
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=root)
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,root/(key+".json"))
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return key
def load(root,key,scope):
    if not re.fullmatch(r"[0-9a-f]{64}",key):raise ValueError("Invalid model identifier")
    with (Path(root)/(key+".json")).open("rb") as f:data=f.read(2000001)
    if len(data)>2000000 or hashlib.sha256(data).hexdigest()!=key:raise ValueError("Integrity failure")
    a=json.loads(data)
    if a["scope"]!=scope or a["schema_version"]!=1 or a["promotion_allowed"] is not False:raise ValueError("Scope or policy mismatch")
    return a

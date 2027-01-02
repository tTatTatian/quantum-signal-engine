"""Offline inference only; never authorizes signals or execution."""
import hashlib,json
import numpy as np
import pandas as pd
from lightgbm import Booster as LGBBooster
from xgboost import Booster as XGBBooster,DMatrix

def predict(report,scope,features,expected_dataset_id,expected_digest):
    def wait(reason):
        return dict(status="UNAVAILABLE",reason=reason,signal="WAIT",probability=None,promotion_allowed=False)
    try:
        raw=json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
        if hashlib.sha256(raw).hexdigest()!=expected_digest:return wait("INTEGRITY")
        if report["scope"]!=scope or report["dataset_id"]!=expected_dataset_id or report["promotion_allowed"] is not False:return wait("SCOPE")
        a=report["artifacts"]
        if a["schema_version"]!=1 or a["execution_enabled"] is not False:return wait("POLICY")
        cols=a["feature_columns"]
        if not cols or len(cols)>256 or len(set(cols))!=len(cols) or set(features)!=set(cols):return wait("FEATURE_SCHEMA")
        x=np.array([features[k] for k in cols],dtype=float)
        if x.shape!=(len(cols),) or not np.isfinite(x).all():return wait("FEATURE_VALUES")
        order=a["model_order"]
        if order!=["logistic","lightgbm","xgboost"]:return wait("MODEL_ORDER")
        weights=np.asarray(a["weights"],dtype=float)
        if weights.shape!=(3,) or not np.isfinite(weights).all() or (weights<0).any() or not np.isclose(weights.sum(),1):return wait("WEIGHTS")
        m=a["models"];l=m["logistic"]
        if [m[k]["format"] for k in order]!=["logistic_numeric","lightgbm_text","xgboost_json"]:return wait("FORMAT")
        mean,scale,coef=[np.asarray(l[k],dtype=float) for k in ("mean","scale","weights")]
        if any(v.shape!=x.shape or not np.isfinite(v).all() for v in (mean,scale,coef)) or (scale<=0).any():return wait("NORMALIZATION")
        z=float(np.dot((x-mean)/scale,coef)+l["intercept"])
        if not np.isfinite(z):return wait("LOGIT")
        p1=float(1/(1+np.exp(-np.clip(z,-700,700))))
        frame=pd.DataFrame([x],columns=cols)
        if any(len(m[k]["model"])>20000000 for k in ("lightgbm","xgboost")):return wait("MODEL_SIZE")
        lb=LGBBooster(model_str=m["lightgbm"]["model"])
        if lb.num_feature()!=len(cols):return wait("MODEL_FEATURES")
        p2=float(lb.predict(frame,num_threads=1)[0])
        xb=XGBBooster(params={"nthread":1});xb.load_model(bytearray(m["xgboost"]["model"].encode()))
        p3=float(xb.predict(DMatrix(frame))[0])
        p=np.array([p1,p2,p3])
        if not np.isfinite(p).all() or (p<0).any() or (p>1).any():return wait("PREDICTION")
        cx,cy=[np.asarray(a["calibration"][k],dtype=float) for k in ("x","y")]
        if cx.ndim!=1 or cx.shape!=cy.shape or len(cx)<2 or not np.isfinite(cx).all() or not np.isfinite(cy).all() or (np.diff(cx)<=0).any() or (np.diff(cy)<0).any() or (cx<0).any() or (cx>1).any() or (cy<0).any() or (cy>1).any():return wait("CALIBRATION")
        spread=float(p.max()-p.min())
        raw_p=float(np.dot(weights,p))
        return dict(status="RESEARCH_ONLY",signal="WAIT",probability=None,research_probability=float(np.interp(raw_p,cx,cy)) if spread<=.25 else None,raw_probability=raw_p,disagreement=spread,model_probabilities=dict(zip(order,p.tolist())),promotion_allowed=False,scope=scope)
    except Exception as e:return wait(type(e).__name__)

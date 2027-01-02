"""Fixed candidate comparison on chronological holdout; no automatic selection."""
from qse_freqai_dataset import export
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss,log_loss
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from lightgbm import LGBMClassifier
from xgboost import XGBClassifier
def compare(dataset,split):
    rows=dataset["manifest"]["rows"]
    if len(rows)<160:return {"status":"INSUFFICIENT_DATA","promotion_allowed":False}
    cut=pd.Timestamp(rows[int(len(rows)*.6)]["origin"])
    test_cut=pd.Timestamp(rows[int(len(rows)*.8)]["origin"])
    d=export(dataset,cut)
    later=export(dataset,test_cut)
    calibration=d["test"][d["test"]["date"]<test_cut].copy()
    eligible={pd.Timestamp(row["origin"]) for row in rows if pd.Timestamp(row["outcome_available_at"])<test_cut}
    calibration=calibration[calibration["date"].isin(eligible)]
    d["test"]=later["test"]
    a,b=d["train"],d["test"];f=d["feature_columns"];y=d["target_column"]
    if len(a)<100 or len(b)<30 or len(calibration)<30 or a[y].nunique()!=2 or calibration[y].nunique()!=2:return {"status":"INSUFFICIENT_DATA","promotion_allowed":False}
    if len(a)>100000 or len(f)>256:raise ValueError("Training budget exceeded")
    models={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=500,random_state=42)),"lightgbm":LGBMClassifier(n_estimators=100,max_depth=4,num_leaves=15,n_jobs=1,random_state=42,verbosity=-1),"xgboost":XGBClassifier(n_estimators=100,max_depth=3,learning_rate=.05,n_jobs=1,random_state=42,tree_method="hist")}
    artifacts={};scores={};base=float(a[y].mean());predictions=[];cal_predictions=[]
    for name,model in models.items():
        model.fit(a[f],a[y])
        if name=="lightgbm":
            artifacts[name]={"format":"lightgbm_text","model":model.booster_.model_to_string()}
        elif name=="xgboost":
            artifacts[name]={"format":"xgboost_json","model":model.get_booster().save_raw(raw_format="json").decode("utf-8")}
        else:
            scaler,clf=model.steps[0][1],model.steps[1][1]
            artifacts[name]={"format":"logistic_numeric","mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),"weights":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0])}
        p=model.predict_proba(b[f])[:,1]
        predictions.append(p)
        cal_predictions.append(model.predict_proba(calibration[f])[:,1])
        scores[name]={"brier":float(brier_score_loss(b[y],p)),"log_loss":float(log_loss(b[y],p,labels=[0,1]))}
    losses=np.array([brier_score_loss(calibration[y],p) for p in cal_predictions])
    weights=1/(losses+.05);weights=weights/weights.sum()
    ensemble=np.average(predictions,axis=0,weights=weights)
    cal_ensemble=np.average(cal_predictions,axis=0,weights=weights)
    calibrator=IsotonicRegression(out_of_bounds="clip").fit(cal_ensemble,calibration[y])
    calibrated=calibrator.predict(ensemble)
    disagreement=np.max(predictions,axis=0)-np.min(predictions,axis=0)
    # Weights and calibrator fitted exclusively on pre-test observations.
    ensemble_report={"brier":float(brier_score_loss(b[y],ensemble)),"log_loss":float(log_loss(b[y],ensemble,labels=[0,1])),"mean_disagreement":float(np.mean(disagreement)),"high_disagreement_fraction":float(np.mean(disagreement>.25)),"weights":weights.tolist(),"calibration_status":"RESEARCH_ONLY","calibrated_brier":float(brier_score_loss(b[y],calibrated)),"calibration_samples":len(calibration),"equal_weight_brier":float(brier_score_loss(b[y],np.mean(predictions,axis=0))),"train_cut":cut.isoformat(),"test_cut":test_cut.isoformat()}
    return {"artifacts":{"schema_version":1,"feature_columns":f,"models":artifacts,"model_order":list(models),"weights":weights.tolist(),"calibration":{"x":calibrator.X_thresholds_.tolist(),"y":calibrator.y_thresholds_.tolist()},"execution_enabled":False},"ensemble":ensemble_report,"status":"RESEARCH_ONLY","dataset_id":d["dataset_id"],"scope":d["scope"],"train_samples":len(a),"test_samples":len(b),"purged":d["purged"],"baseline_brier":float(brier_score_loss(b[y],[base]*len(b))),"scores":scores,"promotion_allowed":False,"calibrated":True}

"""Fixed candidate comparison on chronological holdout; no automatic selection."""
from qse_freqai_dataset import export
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss,log_loss
import numpy as np
from lightgbm import LGBMClassifier
from xgboost import XGBClassifier
def compare(dataset,split):
    d=export(dataset,split)
    a,b=d["train"],d["test"];f=d["feature_columns"];y=d["target_column"]
    if len(a)<100 or len(b)<30 or a[y].nunique()!=2:return {"status":"INSUFFICIENT_DATA","promotion_allowed":False}
    if len(a)>100000 or len(f)>256:raise ValueError("Training budget exceeded")
    models={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=500,random_state=42)),"lightgbm":LGBMClassifier(n_estimators=100,max_depth=4,num_leaves=15,n_jobs=1,random_state=42,verbosity=-1),"xgboost":XGBClassifier(n_estimators=100,max_depth=3,learning_rate=.05,n_jobs=1,random_state=42,tree_method="hist")}
    scores={};base=float(a[y].mean());predictions=[]
    for name,model in models.items():
        model.fit(a[f],a[y])
        p=model.predict_proba(b[f])[:,1]
        predictions.append(p)
        scores[name]={"brier":float(brier_score_loss(b[y],p)),"log_loss":float(log_loss(b[y],p,labels=[0,1]))}
    ensemble=np.mean(predictions,axis=0)
    disagreement=np.max(predictions,axis=0)-np.min(predictions,axis=0)
    # Equal weights fixed before holdout; no calibration fitted on holdout.
    ensemble_report={"brier":float(brier_score_loss(b[y],ensemble)),"log_loss":float(log_loss(b[y],ensemble,labels=[0,1])),"mean_disagreement":float(np.mean(disagreement)),"high_disagreement_fraction":float(np.mean(disagreement>.25)),"weights":[1/3]*3,"calibration_status":"REQUIRES_SEPARATE_CALIBRATION_PARTITION"}
    return {"ensemble":ensemble_report,"status":"RESEARCH_ONLY","dataset_id":d["dataset_id"],"scope":d["scope"],"train_samples":len(a),"test_samples":len(b),"purged":d["purged"],"baseline_brier":float(brier_score_loss(b[y],[base]*len(b))),"scores":scores,"promotion_allowed":False,"calibrated":False}

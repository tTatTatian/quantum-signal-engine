"""Dependency-free research classifier; fit preprocessing on training only."""
from math import exp,isfinite,sqrt
def sigmoid(z):
    return 1/(1+exp(-max(-40,min(40,z))))
def predict(model,x):
    if len(x)!=len(model["weights"]) or any(not isfinite(v) for v in x):raise ValueError("Invalid features")
    return sigmoid(model["bias"]+sum(w*(v-m)/s for w,v,m,s in zip(model["weights"],x,model["mean"],model["scale"])))
def train(rows,cutoff,min_train=50,min_test=20,epochs=200,lr=.05,l2=.01):
    if cutoff.utcoffset() is None or min_train<2 or min_test<1 or not 1<=epochs<=1000 or not isfinite(lr) or not 0<lr<=1 or not isfinite(l2) or l2<0:raise ValueError("Invalid settings")
    if any(a["origin"]>=b["origin"] for a,b in zip(rows,rows[1:])):raise ValueError("Unordered rows")
    for r in rows:
        if r["origin"].utcoffset() is None or r["outcome_available_at"].utcoffset() is None or r["outcome_available_at"]<=r["origin"] or r["y"] not in (0,1):raise ValueError("Invalid row")
    a=[r for r in rows if r["outcome_available_at"]<cutoff];b=[r for r in rows if r["origin"]>=cutoff]
    if len(a)<min_train or len(b)<min_test or len({r["y"] for r in a})<2:return {"status":"UNAVAILABLE","promotion_allowed":False}
    d=len(a[0]["x"])
    if not 1<=d<=256 or any(len(r["x"])!=d or any(not isfinite(v) for v in r["x"]) for r in a+b):raise ValueError("Invalid features")
    if len(a)*d*epochs>20000000:raise ValueError("Training budget exceeded")
    n=len(a);m=[sum(r["x"][j] for r in a)/n for j in range(d)]
    s=[sqrt(sum((r["x"][j]-m[j])**2 for r in a)/n) or 1. for j in range(d)]
    xs=[([(v-u)/q for v,u,q in zip(r["x"],m,s)],r["y"]) for r in a]
    w=[0.]*d;bias=0.
    for _ in range(epochs):
        g=[0.]*d;gb=0.
        for x,y in xs:
            e=sigmoid(bias+sum(u*v for u,v in zip(w,x)))-y;gb+=e
            for j in range(d):g[j]+=e*x[j]
        w=[v-lr*(g[j]/n+l2*v) for j,v in enumerate(w)];bias-=lr*gb/n
    model={"weights":w,"bias":bias,"mean":m,"scale":s}
    ps=[predict(model,r["x"]) for r in b];base=sum(r["y"] for r in a)/n
    return {"status":"RESEARCH_ONLY","model":model,"train_samples":n,"test_samples":len(b),"brier":sum((p-r["y"])**2 for p,r in zip(ps,b))/len(b),"baseline_brier":sum((base-r["y"])**2 for r in b)/len(b),"promotion_allowed":False,"confidence":None}

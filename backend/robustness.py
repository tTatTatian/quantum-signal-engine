"""Historical R-unit stress scenarios, not portfolio forecasts."""
from math import isfinite
from random import Random
def stress(returns,block=5,trials=2000,seed=42,extra_cost_r=0.,min_samples=30):
    if not 1<=trials<=20000 or block<1 or min_samples<2 or not isfinite(extra_cost_r) or extra_cost_r<0:raise ValueError("Invalid settings")
    if any(not isfinite(x) for x in returns):raise ValueError("Invalid return")
    n=len(returns)
    if n<max(min_samples,block):return {"status":"UNAVAILABLE","samples":n}
    if n*trials>10000000:raise ValueError("Simulation budget exceeded")
    rng=Random(seed);totals=[];drawdowns=[];streaks=[]
    for _ in range(trials):
        path=[]
        while len(path)<n:
            start=rng.randrange(n-block+1)
            path.extend(returns[start:start+block])
        equity=peak=dd=0.;streak=longest=0
        for value in path[:n]:
            value-=extra_cost_r;equity+=value;peak=max(peak,equity);dd=max(dd,peak-equity)
            streak=streak+1 if value<0 else 0;longest=max(longest,streak)
        totals.append(equity);drawdowns.append(dd);streaks.append(longest)
    def quantiles(xs):
        xs=sorted(xs)
        return {str(p):xs[round((len(xs)-1)*p/100)] for p in (5,50,95)}
    return {"status":"RESEARCH_ONLY","samples":n,"trials":trials,"block":block,"seed":seed,"extra_cost_r":extra_cost_r,"cumulative_r":quantiles(totals),"drawdown_r":quantiles(drawdowns),"losing_streak":quantiles(streaks),"negative_path_fraction":sum(x<0 for x in totals)/trials,"confidence":None,"stationarity_verified":False,"portfolio_simulation":False}

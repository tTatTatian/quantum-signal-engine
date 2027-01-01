"""Single-venue observations, not proof of withdrawals or investor intent."""
from datetime import datetime
from live_orderbook import fetch_depth
from live_derivatives import fetch_derivatives
def collect(previous=None,depth=fetch_depth,derivatives=fetch_derivatives):
    previous=previous or {};current=dict(previous);events=[];statuses={}
    def emit(r,category,headline,fact):
        t=r["observed_at"];market=r["market"]
        events.append({"event_id":market+"|"+category+"|"+t,"source":r["source"],"category":category,"markets":[market],"timeframes":["M1","M5","M15","M30","H1","H4"],"headline":headline,"observed_fact":fact,"event_at":t,"observed_at":t,"severity":None})
    for market in ("ETH/USD","ETH/BTC"):
        r=depth(market);key="depth:"+market;statuses[key]=r["status"]
        if r["status"]!="OBSERVED" or r.get("market")!=market:continue
        m=r["metrics"];old=previous.get(key)
        fact=f"Single venue; band {m['band_bps']} bps; bid quote depth {m['bid_depth_quote']}; ask quote depth {m['ask_depth_quote']}; imbalance {m['imbalance']}; largest bid/ask shares {m['largest_bid_share']}/{m['largest_ask_share']}."
        if old and old["source"]==r["source"] and old["market"]==market:
            age=(datetime.fromisoformat(r["observed_at"])-datetime.fromisoformat(old["observed_at"])).total_seconds()
            a=old["metrics"]
            if 0<age<=300 and a["band_bps"]==m["band_bps"] and abs(m["mid"]/a["mid"]-1)<=.005:
                for side in ("bid","ask"):
                    k=side+"_depth_quote"
                    if a[k]>0:
                        change=m[k]/a[k]-1
                        if change<=-.5:fact+=f" {side} displayed depth fell {abs(change):.1%}; cancellation, execution and repricing not distinguished."
        emit(r,"Liquidity","Order book observation",fact);current[key]=r
    r=derivatives("ETH/USD");key="derivatives:ETH/USD";statuses[key]=r["status"]
    if r["status"]=="OBSERVED" and r.get("instrument")=="PF_ETHUSD" and r.get("market")=="ETH/USD":
        fact=f"ETH/USD perpetual proxy; raw open interest {r['open_interest_raw']}; raw funding {r['funding_rate_raw']}; mark {r['mark_price']}. Units unverified; no liquidation or positioning inference."
        old=previous.get(key)
        if old and old.get("instrument")==r["instrument"] and old.get("source")==r["source"]:
            age=(datetime.fromisoformat(r["observed_at"])-datetime.fromisoformat(old["observed_at"])).total_seconds()
            if 0<age<=300 and old["open_interest_raw"]>0:fact+=f" Raw open interest change {r['open_interest_raw']/old['open_interest_raw']-1:+.1%}; raw funding change {r['funding_rate_raw']-old['funding_rate_raw']:+.8g}."
        emit(r,"Derivatives","Perpetual market observation",fact);current[key]=r
    return {"events":events,"state":current,"statuses":statuses,"coverage_verified":False}

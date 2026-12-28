"""Pivots become visible only on the confirmation candle."""
def confirmed_pivots(candles,left=3,right=3):
    if left<1 or right<1:raise ValueError("Invalid pivot window")
    events=[]
    for confirmed in range(left+right,len(candles)):
        i=confirmed-right
        c=candles[i]
        neighbors=candles[i-left:i]+candles[i+1:confirmed+1]
        if all(c.high>x.high for x in neighbors):
            events.append({"kind":"HIGH","pivot_index":i,"confirmed_index":confirmed,"price":c.high})
        if all(c.low<x.low for x in neighbors):
            events.append({"kind":"LOW","pivot_index":i,"confirmed_index":confirmed,"price":c.low})
    return events

def structure(candles,left=3,right=3):
    events=confirmed_pivots(candles,left,right)
    by_index={}
    for e in events:by_index.setdefault(e["confirmed_index"],[]).append(e)
    high=low=None;trend=0;out=[]
    for i,c in enumerate(candles):
        event=None
        if high is not None and c.close>high:
            event="CHOCH_UP" if trend<0 else "BOS_UP";trend=1;high=None
        elif low is not None and c.close<low:
            event="CHOCH_DOWN" if trend>0 else "BOS_DOWN";trend=-1;low=None
        for e in by_index.get(i,[]):
            if e["kind"]=="HIGH":high=e["price"]
            else:low=e["price"]
        out.append({"trend":trend,"event":event,"resistance":high,"support":low})
    return out

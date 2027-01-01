from pathlib import Path
import numpy as np
import pandas as pd
import civitas_faction_war as m
rows=[];original=m.independence_after_defeat
def audit(owner,P,h,loser,year,order):
    alive=loser in set(owner)
    if alive:
        root=h.root(loser)
        subjects=[s for s in h.parent if s!=loser and h.under(s,loser)]
        sphere=np.array([h.root(s)==root for s in owner])
        total=P[sphere].sum()
        shares=[(P[m.faction_mask(owner,h,s)].sum()/total,s) for s in subjects] if total>0 else []
        share,subject=max(shares,default=(np.nan,-1))
    else:subjects=[];share=np.nan;subject=-1
    rows.append(dict(year=year,battle_order=order,loser=loser+1,surviving=alive,eligible_factions=len(subjects),largest_share=share,largest_faction=subject+1))
    return original(owner,P,h,loser,year,order)
m.independence_after_defeat=audit
try:
    m.run(years=100,initial=(m.P0,m.K0))
finally:m.independence_after_defeat=original
d=pd.DataFrame(rows);d.to_csv(Path(__file__).parent/'faction_defeat_audit.csv',index=False)
print('defeats with eligible factions', (d.eligible_factions>0).sum(),'max share',d.largest_share.max())
print(d[d.eligible_factions>0].sort_values('largest_share',ascending=False).head(8).to_string(index=False))

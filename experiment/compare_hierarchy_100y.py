"""Matched 100-year comparison; no modification of the stage-2 engine."""
from pathlib import Path
import numpy as np
import pandas as pd
import civitas_hierarchy_war as m

OUT=Path(__file__).resolve().parent
hierarchical=m.routes

def local_only(owner,a,b,j,base,hierarchy):
    # Diplomatic hierarchy and same-sphere transit still exist; no foreign troops.
    route=hierarchical(owner,a,b,j,base,hierarchy)
    if route is None:return None
    ad,bd,_=route
    ad[owner!=a]=np.inf;bd[owner!=b]=np.inf
    eligible=np.flatnonzero(np.isfinite(ad)&(base>1e-12))
    if not len(eligible):return None
    return ad,bd,min(eligible,key=lambda q:(ad[q],q))

def depth(s,parent):
    d=0;seen=set()
    while s in parent:
        assert s not in seen
        seen.add(s);s=parent[s];d+=1
    return d

def run():
    print('initial',m.P0.sum(),m.P0[68],flush=True)
    for label,route in [('no_allies',local_only),('hierarchy',hierarchical)]:
        m.routes=route
        try:
            annual,tiles,battles,diplomacy=m.run(years=100,initial=(m.P0,m.K0))
        finally:
            m.routes=hierarchical
        annual['largest_sphere']=tiles.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
        annual['max_depth']=[max(depth(s,dict(zip(t.owner[t.overlord>0],t.overlord[t.overlord>0]))) for s in t.owner.unique()) for _,t in tiles.groupby('year')]
        for name,frame in [('annual',annual),('tiles',tiles),('battles',battles),('diplomacy',diplomacy)]:
            frame.to_csv(OUT/f'hierarchy_{label}_{name}.csv',index=False)
        print(label,annual.iloc[-1].to_dict(),'wars',annual.wars.sum(),'attacker wins',annual.attacker_wins.sum(),'submissions',len(diplomacy),'max depth',annual.max_depth.max(),'max population residual',annual.population_balance_error.abs().max(),flush=True)
if __name__=='__main__':run()

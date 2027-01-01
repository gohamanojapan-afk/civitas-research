"""Replay the historical 83 battles and sweep attack/defense ratio.
No changes to the simulation engine; fixed case weights, fixed defense.
Run from workspace root: python experiment/calibrate_defense50.py
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
import civitas_hierarchy_war as m
out=Path(__file__).resolve().parent
with ZipFile(out/'civitas_hierarchy_100y.zip') as z:
    with z.open('experiment/hierarchy_hierarchy_battles.csv') as f: prior=pd.read_csv(f)
original=m.fight
cases=[]
def capture(*args):
    ans=original(*args)
    cases.append(tuple(x.copy() if isinstance(x,np.ndarray) else x for x in args))
    return ans
m.fight=capture
try:
    _,_,battles,_=m.run(years=100,initial=(m.P0,m.K0))
finally: m.fight=original
pd.testing.assert_frame_equal(battles,prior,check_dtype=False,rtol=1e-9,atol=1e-8)
assert len(cases)==83
print('Historical replay identical:',len(cases),flush=True)
ratios=np.round(np.arange(1.0,2.001,.025),3)
records=[]
max_se=max_iv=0.
for idx,args in enumerate(cases):
    am,bm,extra,j,ad,bd,anchor,capital,new=args
    D=bm.sum()+extra
    assert D>0 and am.sum()>0
    for R in ratios:
        scaled=am*(R*D/am.sum())
        result=original(scaled,bm,extra,j,ad,bd,anchor,capital,new)
        max_iv=max(max_iv,result[9]);max_se=max(max_se,result[10])
        records.append(dict(case=idx+1,year=prior.year.iloc[idx],ratio=R,defender_win=int(result[0]==-1),attack_states=prior.attack_states.iloc[idx],defense_states=prior.defense_states.iloc[idx]))
df=pd.DataFrame(records)
df.to_csv(out/'defense50_sweep.csv',index=False)
curve=df.groupby('ratio').defender_win.agg(['size','sum','mean']).reset_index()
curve.columns=['ratio','cases','defense_wins','defense_win_rate']
curve.to_csv(out/'defense50_curve.csv',index=False)
print(curve.to_string(index=False),flush=True)
v=curve.defense_win_rate.to_numpy()
r=curve.ratio.to_numpy()
def threshold(v):
    ix=np.flatnonzero(v<=.5)
    if not len(ix) or ix[0]==0:return np.nan
    i=ix[0]
    return float(r[i-1]+(r[i]-r[i-1])*(v[i-1]-.5)/(v[i-1]-v[i]))
print('R50',threshold(v),'residuals',max_se,max_iv,flush=True)
wide=df.pivot(index='case',columns='ratio',values='defender_win').to_numpy()
print('nonmonotonic cases',np.any(np.diff(wide,axis=1)>0,axis=1).sum())
# Resampling cases only: sensitivity to case mix; not an independent-world confidence interval.
rng=np.random.default_rng(42)
boot=np.array([threshold(wide[rng.integers(0,len(wide),len(wide))].mean(axis=0)) for _ in range(2000)])
print('case bootstrap 95%',np.nanquantile(boot,[.025,.975]))
for name,mask in [('solo',(prior.attack_states==1)&(prior.defense_states==1)),('coalition',(prior.attack_states>1)|(prior.defense_states>1))]:
    print(name,mask.sum(),threshold(wide[mask].mean(axis=0)))

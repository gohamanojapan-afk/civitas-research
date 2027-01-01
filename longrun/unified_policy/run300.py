from pathlib import Path
import sys
import pandas as pd,numpy as np
import civitas_unified_policy as m
out=Path(__file__).resolve().parent
label=sys.argv[1]
a,t,b,d=m.run(years=300,initial=(m.P0,m.K0),independence_threshold=int(label)/100)
a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
assert (t.groupby('year').size()==91).all()
assert (t.population>=0).all()
assert not b.duplicated(['year','attacker']).any()
assert ((b.ratio>1)&(b.ratio<1.3)).all()
sub=d[d.action=='submission']
assert not pd.concat([b[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})]).duplicated(['year','actor']).any()
assert (d[d.action.isin(['submission','realignment'])].ratio>=1.3).all()
for y,g in t.groupby('year'):
 h=m.Hierarchy({int(r.owner):int(r.overlord) for r in g.itertuples() if r.overlord>0})
 assert all(h.root(int(r.owner))==int(r.root) for r in g.itertuples())
 assert g.owner.nunique()==a.loc[a.year==y,'states'].iloc[0]
 assert g.root.nunique()==a.loc[a.year==y,'spheres'].iloc[0]
for f,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:f.to_csv(out/f'unified300_{label}_{n}.csv',index=False)
cum=a.population.iloc[-1]-a.population.iloc[0]+a.cumulative_deaths.iloc[-1]-a.natural_increase.sum()
assert abs(cum)<1e-6
res=a[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
print(label,a.iloc[-1].to_dict())
print('battle',b.winner.value_counts().to_dict(),'dipl',d.action.value_counts().to_dict(),'last war',b.year.max(),'last diplomacy',d.year.max())
print('first unity',a.loc[a.states==1,'year'].min(),a.loc[a.spheres==1,'year'].min(),'max residuals',res.to_dict(),'cumulative',cum)

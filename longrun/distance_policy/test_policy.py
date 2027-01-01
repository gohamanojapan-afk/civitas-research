from pathlib import Path
import numpy as np,pandas as pd
import civitas_distance_policy as m
p=Path(__file__).resolve().parent
assert np.allclose(m.distance_weight([0,1,2,20,100,np.inf]),[1,.95**3.81,.9**3.81,0,0,0])
a=44
nbs=list(m.neighbors[a])
weak=nbs[0];second=next(j for j in nbs if j!=weak and m.adj[weak,j])
owner=np.arange(m.n)
base=np.zeros(m.n);base[a]=100;base[weak]=10
# Second target initially meets only war criterion; first submission makes it diplomatically eligible.
base[second]=(100*m.distance_weight(1)/1.25)/3
extra=2*base
h=m.Hierarchy({j:a for j in range(m.n) if j not in (a,weak,second)})
def eval_target(j):
 ad,bd,_=m.routes(owner,a,owner[j],j,base,h)
 return m.effective_strength(np.where(np.isfinite(ad),base,0.),np.where(np.isfinite(bd),base,0.),extra[j],ad,bd)
before=m.strength_ratio(*eval_target(second))
assert 1<before<1.3
choice=m.select_target(owner,a,base,extra,h)
assert choice[0]==weak and m.strength_ratio(*choice[-2:])>=1.3
assert h.submit(weak,a)
after=m.strength_ratio(*eval_target(second))
assert after>=1.3 and after>before
choice=m.select_target(owner,a,base,extra,h)
assert choice[0]==second and m.strength_ratio(*choice[-2:])>=1.3
assert h.submit(second,a)
assert m.select_target(owner,a,base,extra,h) is None
print('chain threshold crossing',before,after)
# Directly contiguous two-tile realm: near stronger than far, but selects near;
# two near candidates demonstrate same-distance tie-break.
x=nbs[0];near=nbs[1];near2=next(j for j in nbs if j not in (x,near))
far=next(j for j in m.neighbors[x] if j!=a and not m.adj[a,j])
owner=np.arange(m.n);owner[x]=a
base=np.zeros(m.n);base[a]=100
for j,dist,ratio in [(near,1,1.10),(near2,1,1.20),(far,2,1.25)]:
 base[j]=100*m.distance_weight(dist)/ratio/3
extra=2*base
h=m.Hierarchy({int(j):a for j in set(owner) if j not in (a,near,near2,far)})
c=m.select_target(owner,a,base,extra,h)
assert c[0]==near2 and c[2][a]==1 and 1<m.strength_ratio(*c[-2:])<1.3
print('nearest-tie fixture',near+1,near2+1,far+1,'selected',c[0]+1)
# Make distant target diplomatically eligible: diplomacy takes priority over nearer war.
base[far]*=.7;extra=2*base
c=m.select_target(owner,a,base,extra,h)
assert c[0]==far and m.strength_ratio(*c[-2:])>=1.3
c=m.select_target(owner,a,base,extra,h,asked={(a,far)})
assert c[0]==near2
print('diplomacy precedence and repeat guard OK')
# End-to-end one-year chain on actual 91-tile state.
P=np.full(m.n,1000.); P[[44,45,55]]=[100,2,3]
parent={s:0 for s in range(1,m.n) if s not in [44,45,55]}
a1,t1,b1,d1=m.run(years=1,initial=(P,m.K0),initial_parent=parent,independence=False)
sub=d1[(d1.action=='submission')&(d1.overlord==45)]
assert set(sub.target)=={46,56},sub
print('actual chain',sub[['target','ratio']].to_dict('records'))
# Integrated local check: five years only, original starting input.
annual,tiles,battles,diplomacy=m.run(years=5,initial=(m.P0,m.K0),independence_threshold=.5)
assert len(battles)>0
assert ((battles.ratio>1)&(battles.ratio<1.3)).all()
assert not battles.duplicated(['year','attacker']).any()
assert (diplomacy[diplomacy.action.isin(['submission','realignment'])].ratio>=1.3).all()
assert not diplomacy[diplomacy.action=='submission'].duplicated(['year','overlord','target_root']).any()
for y,g in tiles.groupby('year'):
 parents={int(r.owner):int(r.overlord) for r in g.itertuples() if r.overlord>0}
 hh=m.Hierarchy(parents)
 assert all(hh.root(int(r.owner))==int(r.root) for r in g.itertuples())
assert (tiles.population>=0).all()
res=annual[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=annual.population.iloc[-1]-annual.population.iloc[0]+annual.cumulative_deaths.iloc[-1]-annual.natural_increase.sum()
assert abs(cum)<1e-6
for x,n in [(annual,'annual'),(tiles,'tiles'),(battles,'battles'),(diplomacy,'diplomacy')]:x.to_csv(p/f'local_{n}.csv',index=False)
print('5y',len(battles),'wars',diplomacy.action.value_counts().to_dict(),'max residuals',res.to_dict(),'cumulative',cum)

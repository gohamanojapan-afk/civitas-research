from pathlib import Path
import inspect,sys
import numpy as np,pandas as pd
import civitas_fragmentation as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'annual_politics'))
import civitas_annual_politics as old
for f in ['Hierarchy','routes','distance_weight','effective_strength','select_target','fight','capture','allocation','SphereStability']:
 assert inspect.getsource(getattr(m,f))==inspect.getsource(getattr(old,f)),f
assert not hasattr(m,'negotiate_after_defeat') and not hasattr(m,'independence_after_defeat') and not hasattr(m,'faction_submission')
# Root with two direct children, a grandchild under the stronger branch.
owner=np.arange(m.n);r=44;a=int(m.neighbors[r][0]);b=next(int(j) for j in m.neighbors[r] if not m.adj[a,j] and j!=a)
g=next(int(j) for j in m.neighbors[a] if m.dist[r,j]==2 and not m.adj[b,j])
h=m.Hierarchy({a:r,b:r,g:a})
P=np.zeros(m.n);P[r]=100;P[a]=10;P[b]=5;P[g]=2
base=.1*P;extra=.2*P
assert not m.independence_assessment(owner,base,extra,h,r,a)['eligible']
assert not m.independence_assessment(owner,base,extra,h,r,b)['eligible']
assert m.annual_fragmentation(owner,base,extra,h,1)==[]
parent=h.parent.copy()
P[a]=1000;base=.1*P;extra=.2*P
assert m.independence_assessment(owner,base,extra,h,r,a)['eligible']
assert not m.independence_assessment(owner,base,extra,h,r,b)['eligible']
assert h.parent==parent
before=[v.copy() for v in (P,base,extra,owner)]
F,R,*_=m.allocation(owner)
ev=m.annual_fragmentation(owner,base,extra,h,2)
assert {e['target'] for e in ev}=={a+1,b+1}
assert h.parent=={g:a}
assert all(e['trigger_faction']==a+1 for e in ev)
assert all(np.array_equal(v,w) for v,w in zip(before,(P,base,extra,owner)))
Fn,Rn,*_=m.allocation(owner)
assert np.array_equal(F,Fn) and np.array_equal(R,Rn)
print('Strong branch triggers complete direct-faction split, grandchild retained, no resource or population mutation: PASS')
# Exact boundary with one reachable target. Construct defense to equal existing effective attack.
h=m.Hierarchy({a:r});base=np.zeros(m.n);base[r]=10;base[a]=1;extra=np.zeros(m.n)
check=m.independence_assessment(owner,base,extra,h,r,a)
extra[a]=check['attack_effective']-1
check=m.independence_assessment(owner,base,extra,h,r,a)
assert check['ratio']==1 and check['eligible']
extra[a]-=1e-4;assert not m.independence_assessment(owner,base,extra,h,r,a)['eligible']
print('Exact R=1 accepted; R>1 rejected: PASS')
# All reachable border targets must be safe, not merely one well-defended border.
h=m.Hierarchy({a:r,b:r,g:a});owner2=owner.copy()
other=next(int(j) for j in m.neighbors[r] if j not in (a,b,g))
owner2[other]=a
base=np.zeros(m.n);base[r]=10;base[a]=100;base[other]=.001;base[b]=1
check=m.independence_assessment(owner2,base,2*base,h,r,a)
assert check['reachable_targets']>=2
v=m.Hierarchy({b:r,g:a});choice=m.select_target(owner2,r,base,2*base,v)
# Strong defending branch may still protect its weak border with reinforcements;
# independently verify assessment using all legal routes.
assert (choice is None or not m.faction_mask(owner2,v,a)[choice[0]] or not check['eligible'])
ratios=[]
for j in np.flatnonzero(m.faction_mask(owner2,v,a)&m.adj[m.faction_mask(owner2,v,r)].any(0)):
 route=m.routes(owner2,r,owner2[j],j,base,v)
 if route:
  ad,bd,_=route;A,B=m.effective_strength(np.where(np.isfinite(ad),base,0),np.where(np.isfinite(bd),base,0),2*base[j],ad,bd)
  ratios.append(m.strength_ratio(A,B))
assert check['ratio']==max(ratios)
print('Worst reachable frontier evaluated: PASS')
# Detached non-contiguous branch has no possible old sovereign attack.
far=next(int(j) for j in range(m.n) if m.dist[r,j]>=3)
h=m.Hierarchy({far:r});base=np.zeros(m.n);base[r]=10;base[far]=1
assert m.independence_assessment(owner,base,2*base,h,r,far)['eligible']
base[far]=0;assert not m.independence_assessment(owner,base,2*base,h,r,far)['eligible']
print('No feasible attack vs empty branch handled: PASS')
# A breakaway root may take its external action that year.
P=np.ones(m.n);P[a]=1000.;K=P.copy()
seen=[];select=m.select_target
def track(owner,a0,base,extra,hierarchy,*args):
 seen.append((a0,hierarchy.root(a0)))
 return select(owner,a0,base,extra,hierarchy,*args)
m.select_target=track
aa,tt,bb,dd=m.run(years=1,initial=(P,K),initial_parent={a:r,b:r})
m.select_target=select
assert (a,a) in seen and set(dd[dd.action=='independence'].target)=={a+1,b+1}
print('Same-year external action right retained: PASS')
# Integrated 5-year test.
aa,tt,bb,dd=m.run(years=5,initial=(m.P0,m.K0))
sub=dd[dd.action=='submission']
actions=pd.concat([bb[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})])
assert not actions.duplicated(['year','actor']).any()
assert ((bb.ratio>1)&(bb.ratio<1.3)).all() and (sub.ratio>=1.3).all()
ind=dd[dd.action=='independence']
assert (ind.trigger_ratio<=1).all() and not (dd.action=='realignment').any()
for yr,d in tt.groupby('year'):
 h=m.Hierarchy({int(r.owner):int(r.overlord) for r in d.itertuples() if r.overlord>0})
 assert len(d)==91 and all(h.root(int(r.owner))==r.root for r in d.itertuples())
assert (tt.population>=0).all()
res=aa[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('5-year:',len(bb),'wars',dd.action.value_counts().to_dict(),'spheres',aa.spheres.iloc[-1], 'fragmentations',ind.groupby(['year','sphere_root']).ngroups)
print('residuals',res.to_dict(),'cumulative',cum)

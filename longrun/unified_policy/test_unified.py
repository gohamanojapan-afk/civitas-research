from pathlib import Path
import sys
import numpy as np,pandas as pd
import civitas_unified_policy as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'subtree_policy'))
import civitas_subtree_policy as old

# Controlled tests: same sphere, all but three foreign tiles under the attacker.
a=44;owner=np.arange(m.n)
near,tie=list(m.neighbors[a])[:2]
far=next(i for i in range(m.n) if m.dist[a,i]==2 and not m.adj[near,i] and not m.adj[tie,i])
foreign={near,tie,far}
h=m.Hierarchy({i:a for i in range(m.n) if i!=a and i not in foreign})
base=np.zeros(m.n);base[a]=100.
def strength_set(j,ratio):
 ad,bd,_=m.routes(owner,a,j,j,base,h)
 A=base[a]*m.distance_weight(ad[a])
 base[j]=A/(3*ratio)
def pick():
 return m.select_target(owner,a,base,2*base,h)
def old_pick():
 return old.select_target(owner,a,base,2*base,h)
strength_set(near,1.15);strength_set(tie,.9);strength_set(far,5.)
c=pick();assert c[0]==near and 1<m.strength_ratio(*c[-2:])<1.3
assert old_pick()[0]==far
print('near war overrides distant submission: PASS')
strength_set(near,1.5);strength_set(far,1.15)
c=pick();assert c[0]==near and m.strength_ratio(*c[-2:])>=1.3
print('near submission overrides distant war: PASS')
strength_set(tie,1.8)
assert pick()[0]==tie
print('same distance, weakest effective defense wins: PASS')
strength_set(near,1.2999);strength_set(tie,.9);strength_set(far,.9)
assert m.strength_ratio(*pick()[-2:])<1.3
strength_set(near,1.3001)
assert m.strength_ratio(*pick()[-2:])>=1.3
strength_set(near,.999);assert pick() is None
print('thresholds and no eligible target: PASS')
# Verify frontier and independently enumerate nearest selection at every actual choice;
# compare identical battle, diplomacy, capacity, and hierarchy routines with previous source.
assert m.EXPONENT==old.EXPONENT and m.D0==old.D0 and m.D1==old.D1
import inspect
for name in ['routes','effective_strength','fight','capture','allocation','faction_submission','negotiate_after_defeat','independence_after_defeat','Hierarchy']:
 assert inspect.getsource(getattr(m,name))==inspect.getsource(getattr(old,name)),name
original=m.select_target; audit=[]
def checked(owner,a,base,extra,hierarchy,submission_ratio=m.SUBMISSION_RATIO):
 c=original(owner,a,base,extra,hierarchy,submission_ratio)
 root=np.array([hierarchy.root(s) for s in owner]);sphere=root==hierarchy.root(a)
 subtree=np.array([hierarchy.under(s,a) for s in owner])
 reach=np.isfinite(m.bfs(a,sphere))&subtree
 keys=[]
 if base[a]>1e-12:
  for j in np.flatnonzero(m.adj[reach].any(0)&~sphere):
   r=m.routes(owner,a,owner[j],j,base,hierarchy)
   if r is None:continue
   ad,bd,_=r
   Ae,Be=m.effective_strength(np.where(np.isfinite(ad),base,0.),np.where(np.isfinite(bd),base,0.),extra[j],ad,bd)
   if Ae>Be and Ae>0: keys.append((ad[a],Be,int(j)))
 if not keys:assert c is None
 else:
  j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=c
  assert (ad[a],Be,int(j))==min(keys)
  assert root[j]!=hierarchy.root(a) and m.adj[reach,j].any()
  assert not np.any((am>0)&~subtree)
  assert not np.any((am>0)&(bm>0))
  audit.append(dict(actor=a+1,target=j+1,capital_distance=ad[a],ratio=m.strength_ratio(Ae,Be),eligible_count=len(keys)))
 return c
m.select_target=checked
aa,tt,bb,dd=m.run(years=5,initial=(m.P0,m.K0),independence_threshold=.5)
sub=dd[dd.action=='submission'].copy()
actions=pd.concat([bb[['year','attacker']].rename(columns={'attacker':'actor'}).assign(action='war'),sub[['year','overlord']].rename(columns={'overlord':'actor'}).assign(action='submission')],ignore_index=True)
assert not actions.duplicated(['year','actor']).any()
assert ((bb.ratio>1)&(bb.ratio<1.3)).all()
assert (dd[dd.action.isin(['submission','realignment'])].ratio>=1.3).all()
assert len(bb)>0 and len(sub)>0
assert len(audit)==len(actions)
for yr,g in tt.groupby('year'):
 hh=m.Hierarchy({int(r.owner):int(r.overlord) for r in g.itertuples() if r.overlord>0})
 assert all(hh.root(int(r.owner))==int(r.root) for r in g.itertuples())
 assert len(g)==91
assert (tt.population>=0).all()
res=aa[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy'),(actions,'actions'),(pd.DataFrame(audit),'selection_audit')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('5y PASS: wars',len(bb),'submissions',len(sub),'max actions per actor-year',actions.groupby(['year','actor']).size().max(),'states',aa.states.iloc[-1],'spheres',aa.spheres.iloc[-1])
print('max residuals',res.to_dict(),'cumulative',cum)
print('Year breakdown:',actions.groupby(['year','action']).size().unstack(fill_value=0).to_string())

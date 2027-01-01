from pathlib import Path
import numpy as np,pandas as pd
import sys
import civitas_subtree_policy as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'distance_policy'))
import civitas_distance_policy as old
# The old frozen deadlock: all 17 tiles of sphere 69 and 13 external frontier targets.
t=pd.read_csv(p.parent/'distance_policy/policy300_50_tiles.csv').query('year==300').sort_values('tile')
owner=t.owner.to_numpy()-1;P=t.population.to_numpy();base=.1*P;extra=.2*P
h=m.Hierarchy({int(r.owner)-1:int(r.overlord)-1 for r in t.itertuples() if r.overlord>0})
a=68;root=np.array([h.root(x) for x in owner]);subtree=np.array([h.under(x,a) for x in owner])
front=np.flatnonzero(m.adj[subtree].any(0)&(root!=a))
assert len(front)==13 and old.select_target(owner,a,base,extra,h) is None
c=m.select_target(owner,a,base,extra,h)
assert c is not None and c[0] in front and m.strength_ratio(*c[-2:])>=1.3
assert not m.adj[owner==a,c[0]].any()
print('frozen 69: 0 ->',len(front),'candidate borders; selected',c[0]+1,'ratio',m.strength_ratio(*c[-2:]))
# All sovereigns, all descendant depths. Any selected target must border reachable subtree,
# must not belong to same ultimate sphere. Compare old/new route and effective force.
eligible=[]
for a in sorted(set(owner)):
 sphere=root==h.root(a);subtree=np.array([h.under(x,a) for x in owner])
 reachable=np.isfinite(m.bfs(a,sphere))&subtree
 c=m.select_target(owner,a,base,extra,h)
 if c is None:continue
 j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=c
 assert m.adj[reachable,j].any() and not sphere[j] and h.root(b)!=h.root(a)
 assert not np.any((am>0)&(~subtree))
 od=old.routes(owner,a,b,j,base,h);assert np.array_equal(ad,od[0]) and np.array_equal(bd,od[1])
 assert np.allclose([Ae,Be],old.effective_strength(am,bm,extra[j],ad,bd))
 eligible.append(dict(attacker=a+1,target=j+1,ratio=m.strength_ratio(Ae,Be),old_direct_border=bool(m.adj[owner==a,j].any())))
pd.DataFrame(eligible).to_csv(p/'frozen_choices.csv',index=False)
print('frozen eligible actors',len(eligible))
# Controlled case: capital has child and grandchild. A target beyond the grandchild
# is reachable; same foreign target is not accessible to a sibling with no own border.
a=44;x=next(iter(m.neighbors[a]));y=next(j for j in m.neighbors[x] if m.dist[a,j]==2)
j=next(j for j in m.neighbors[y] if m.dist[a,j]==3 and not m.adj[x,j])
sib=next(k for k in m.neighbors[a] if k not in (x,y,j) and not m.adj[k,j])
owner=np.arange(m.n)
parents={i:a for i in range(m.n) if i not in (a,j,x,y)};parents[x]=a;parents[y]=x
h=m.Hierarchy(parents)
base=np.zeros(m.n);base[a]=100;base[x]=40;base[y]=30;base[sib]=10000
# Sibling's massive force is unavailable when x declares.
base[j]=200;extra=2*base
r=m.routes(owner,x,j,j,base,h);ad,bd,_=r
assert np.isinf(ad[sib]) and np.isinf(ad[a])
# Lower target force for x to reach war band; only frontier from grandchild is permitted.
am=np.where(np.isfinite(ad),base,0.);Aeff=am@m.distance_weight(ad)
base[j]=Aeff/1.2/3;extra=2*base
c=m.select_target(owner,x,base,extra,h)
assert c is not None and c[0]==j and 1<m.strength_ratio(*c[-2:])<1.3
assert old.select_target(owner,x,base,extra,h) is None
assert m.select_target(owner,sib,base,extra,h) is None
print('grandchild border and nearest war; no sibling/parent troops or border')
# In virtual faction negotiations, x's descendant border is permitted; no actual hierarchy mutation.
h2=m.Hierarchy(dict(parents,**{})|{j:a})
before=h2.parent.copy()
base[j]*=.7;extra=2*base
assert old.faction_submission(owner,base,extra,h2,x,j,1.3) is None
assert m.faction_submission(owner,base,extra,h2,x,j,1.3) is not None
assert before==h2.parent
print('virtual faction border test passed')
# Five-year end-to-end only; unchanged actual battle/governance functions.
aa,tt,bb,dd=m.run(years=5,initial=(m.P0,m.K0),independence_threshold=.5)
assert not bb.duplicated(['year','attacker']).any()
assert ((bb.ratio>1)&(bb.ratio<1.3)).all()
assert (dd[dd.action.isin(['submission','realignment'])].ratio>=1.3).all()
assert not dd[dd.action=='submission'].duplicated(['year','overlord','target_root']).any()
for yr,g in tt.groupby('year'):
 hh=m.Hierarchy({int(r.owner):int(r.overlord) for r in g.itertuples() if r.overlord>0})
 assert all(hh.root(int(r.owner))==int(r.root) for r in g.itertuples())
assert (tt.population>=0).all()
res=aa[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('5y',bb.winner.value_counts().to_dict(),dd.action.value_counts().to_dict(),'states',aa.states.iloc[-1],'spheres',aa.spheres.iloc[-1],'max residuals',res.to_dict(),'cumulative',cum)

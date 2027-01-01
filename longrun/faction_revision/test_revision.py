from pathlib import Path
import sys, inspect
import numpy as np,pandas as pd
import civitas_faction_revision as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'absorption'))
import civitas_absorption as old
for f in ['allocation','capture','Hierarchy','routes','distance_weight','effective_strength','fight','select_target','SubordinationClock','annual_fragmentation']:
 assert inspect.getsource(getattr(m,f))==inspect.getsource(getattr(old,f)),f
x=pd.read_csv(p.parent/'absorption/long_on_tiles.csv')
x=x[x.year==60].sort_values('tile');owner=x.owner.to_numpy()-1;P=x.population.to_numpy();root=68
h=m.Hierarchy({int(r.owner)-1:int(r.overlord)-1 for r in x.itertuples() if r.overlord})
prev=h.parent.copy();rows=[]
for s in sorted(k for k,v in prev.items() if v==root):
 a=old.independence_assessment(owner,.1*P,.2*P,h,root,s);b=m.independence_assessment(owner,.1*P,.2*P,h,root,s)
 rows.append(dict(faction=s+1,old_ratio=a['ratio'],**b))
assert h.parent==prev
assert {r['faction'] for r in rows if r['eligible']}=={37,38,48,78}
e=m.annual_fragmentation(owner,.1*P,.2*P,h,61)
assert len(e)==8 and len(set(h.root(s) for s in owner))==9
assert h.parent=={k:v for k,v in prev.items() if v!=root}
pd.DataFrame(rows).to_csv(p/'static_60y.csv',index=False)
print('60y snapshot: four eligible; eight branches released; descendants retained: PASS')
# Thresholds strict; fixture with 3% subordinate tests five settings and age.
r=44;b=int(m.neighbors[r][0])
for threshold in [.01,.02,.03,.05,.10]:
 m.food_share[:]=0;m.transactions.clear();o=np.arange(m.n);P=np.ones(m.n);P[r]=970;P[b]=30;K=P+100;base=.1*P;extra=.2*P;c=m.allocation(o)[3];h=m.Hierarchy({b:r});clock=m.SubordinationClock(h)
 F,R,*_=m.allocation(o);pp=P.sum()
 c,e,dk=m.annual_absorption(o,P,K,base,extra,h,clock,4,c,threshold);assert not e
 c,e,dk=m.annual_absorption(o,P,K,base,extra,h,clock,5,c,threshold);assert bool(e)==(threshold>.03)
 Fn,Rn,*_=m.allocation(o);assert np.isclose(P.sum(),pp) and np.isclose(F.sum(),Fn.sum()) and np.isclose(R.sum(),Rn.sum())
 print('threshold',threshold,'eligible',bool(e),'PASS')
# Internal hierarchy and owner changes independently reset stability; unchanged observations do not.
o=np.arange(m.n);g=int(m.neighbors[b][0]);g=next(int(q) for q in m.neighbors[b] if q not in (r,b));h=m.Hierarchy({b:r,g:b});st=m.SphereStability(o,h,50)
h.parent[g]=r;st.observe(o,h,5);assert st.last_change==5
h.parent[g]=b;st.observe(o,h,5);assert st.last_change==5
o[b]=r;del h.parent[b];h.parent[g]=r;st.observe(o,h,10);assert st.last_change==10
st.observe(o,h,59);assert not st.done(59);assert st.done(60)
print('Stability resets on internal changes; 50-year window: PASS')
aa,tt,bb,dd=m.run(years=10,initial=(m.P0,m.K0),absorption_ratio=.01)
sub=dd[dd.action=='submission'];ab=dd[dd.action=='absorption']
actions=pd.concat([bb[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})]);assert not actions.duplicated(['year','actor']).any()
if len(ab): assert (ab.subordination_years>=5).all() and (ab.ratio<.01).all() and ab[['food_error','industry_error','food_K_error','population_error']].abs().max().max()<1e-8
for yr,d in tt.groupby('year'):
 h=m.Hierarchy({int(r.owner):int(r.overlord) for r in d.itertuples() if r.overlord>0})
 assert len(d)==91 and all(h.root(int(r.owner))==r.root for r in d.itertuples())
assert (tt.population>=0).all()
res=aa.filter(regex='error').abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('10-year:',len(bb),'wars',dd.action.value_counts().to_dict(),'spheres',aa.spheres.iloc[-1],'states',aa.states.iloc[-1])
print('residuals',res.to_dict(),'cumulative',cum)

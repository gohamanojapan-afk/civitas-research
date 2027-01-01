from pathlib import Path
import sys,inspect
import numpy as np,pandas as pd
import civitas_annual_politics as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'unified_policy'))
import civitas_unified_policy as old
for f in ['Hierarchy','select_target','routes','effective_strength','faction_submission','negotiate_after_defeat','independence_after_defeat','fight','capture','allocation']:
 assert inspect.getsource(getattr(m,f))==inspect.getsource(getattr(old,f)),f
# Isolated hierarchy: two adjacent vassals, one wins the other by existing rule.
owner=np.arange(m.n)
a=44;b=int(m.neighbors[a][0]);r=0 if 0 not in (a,b) else 1
h=m.Hierarchy({a:r,b:r})
P=np.zeros(m.n);P[a]=100;P[b]=10;P[r]=200
base=.1*P;extra=.2*P
before=(P.copy(),owner.copy(),base.copy(),extra.copy())
st=m.SphereStability(owner,h)
real,ind=m.annual_politics(owner,P,base,extra,h,1,1.3,.5)
assert len(real)==1 and not ind and h.parent[b]==a
assert real[0]['phase']=='annual_prewar' and real[0]['battle_order'] is None
st.observe(owner,h,1);assert st.last_change==0
assert all(np.array_equal(x,y) for x,y in zip(before,(P,owner,base,extra)))
print('Annual faction negotiation, no defeat; internal reparent does not reset timer: PASS')
# Now lower the root population; the same faction separates alongside its descendant.
P[r]=50;base=.1*P;extra=.2*P
real,ind=m.annual_politics(owner,P,base,extra,h,2,1.3,.5)
assert len(ind)==1 and ind[0]['target']==a+1 and h.root(b)==a
st.observe(owner,h,2);assert st.last_change==2
assert not st.done(51) and st.done(52)
# Even if same-year split and resubmission restore initial map, count resets.
assert h.submit(a,r);st.observe(owner,h,53)
assert st.last_change==53 and not st.done(102) and st.done(103)
print('Annual independence and transient sphere change reset timer: PASS')
# One actual year from an oversized vassal; verify it gets its own war/diplomacy evaluation.
P=np.ones(m.n);P[a]=10000.;K=P.copy()
parent={a:r}
seen=[];selector=m.select_target
def check_choice(owner,a0,base,extra,hierarchy,*args):
 seen.append((a0,hierarchy.root(a0)))
 return selector(owner,a0,base,extra,hierarchy,*args)
m.select_target=check_choice
aa,tt,bb,dd=m.run(years=1,initial=(P,K),initial_parent=parent,negotiation=False)
m.select_target=selector
assert (a,a) in seen
assert dd[dd.action=='independence'].target.eq(a+1).any()
print('Newly independent state eligible in same-year external phase: PASS')
# Real stopping behavior without dynamic events; no war and zero population.
zeros=np.zeros(m.n)
aa,tt,bb,dd=m.run(years=60,initial=(zeros,zeros))
assert aa.year.iloc[-1]==50 and aa.stop_reason.iloc[-1]=='stable' and aa.last_sphere_change_year.iloc[-1]==0
aa2,*_=m.run(years=3,initial=(zeros,zeros))
assert aa2.year.iloc[-1]==3 and aa2.stop_reason.iloc[-1]=='year_limit'
try:m.run(years=301)
except ValueError:pass
else:raise AssertionError('cap not enforced')
print('Actual 50-year early termination and hard limit: PASS')
# 5-year integrated trial from original population distribution.
aa,tt,bb,dd=m.run(years=5,initial=(m.P0,m.K0))
sub=dd[dd.action=='submission']
actions=pd.concat([bb[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})])
assert not actions.duplicated(['year','actor']).any()
assert ((bb.ratio>1)&(bb.ratio<1.3)).all()
assert (dd[dd.action.isin(['realignment','submission'])].ratio>=1.3).all()
internal=dd[dd.action.isin(['independence','realignment'])]
assert len(internal)>0 and internal.phase.eq('annual_prewar').all() and internal.battle_order.isna().all()
for year,g in tt.groupby('year'):
 h=m.Hierarchy({int(r.owner):int(r.overlord) for r in g.itertuples() if r.overlord>0})
 assert len(g)==91 and all(h.root(int(r.owner))==r.root for r in g.itertuples())
assert (tt.population>=0).all()
res=aa[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('5y:',len(bb),'wars',dd.action.value_counts().to_dict(),'spheres',aa.spheres.iloc[-1])
print('max residual',res.to_dict(),'cumulative',cum)

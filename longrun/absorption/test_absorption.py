from pathlib import Path
import sys,inspect
import numpy as np,pandas as pd
import civitas_absorption as m
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'fragmentation'))
import civitas_fragmentation as old
for f in ['capture','allocation','annual_fragmentation','independence_assessment','Hierarchy','routes','select_target','fight','SphereStability']:
 assert inspect.getsource(getattr(m,f))==inspect.getsource(getattr(old,f)),f
def fixture():
 m.food_share[:]=0;m.transactions.clear()
 owner=np.arange(m.n);r=44;b=int(m.neighbors[r][0]);g=next(int(j) for j in m.neighbors[b] if j!=r);v=next(int(j) for j in m.neighbors[r] if j not in (b,g))
 P=np.ones(m.n);P[r]=10000;P[b]=20;P[g]=10;P[v]=300
 K=P+100; base=.1*P;extra=.2*P;c=m.allocation(owner)[3]
 h=m.Hierarchy({b:r,g:b,v:r});clock=m.SubordinationClock(h)
 return owner,P,K,base,extra,c,h,clock,r,b,g,v
owner,P,K,base,extra,c,h,clock,r,b,g,v=fixture()
before=[x.copy() for x in [owner,P,K,base,extra]]
c0,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,4,c)
assert not e and all(np.array_equal(x,y) for x,y in zip(before,[owner,P,K,base,extra]))
assert clock.age(b,4)==4
F,R,*_=m.allocation(owner)
c,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,5,c)
assert len(e)==1 and e[0]['target']==b+1 and e[0]['subordination_years']==5
assert owner[b]==r and h.parent=={g:r,v:r} and clock.age(g,5)==0
assert clock.age(v,5)==5
assert np.isclose(P.sum(),before[1].sum()) and np.allclose(K-before[2],dk)
Fn,Rn,*_=m.allocation(owner);assert np.isclose(F.sum(),Fn.sum()) and np.isclose(R.sum(),Rn.sum())
assert e[0]['promoted_children']==1 and e[0]['acquired_tiles']==1
print('Year 4 rejected; year 5 accepted; subordinate child retained, new link clock resets; resource/population conservation: PASS')
# Exact 1% not accepted; one below threshold accepted.
owner,P,K,base,extra,c,h,clock,r,b,g,v=fixture()
h=m.Hierarchy({b:r});clock=m.SubordinationClock(h)
P[r]=990;P[b]=10;K=P+100;base=.1*P;extra=.2*P
assert base[b]==.01*(base[b]+base[r])
c,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,5,c);assert not e
P[b]=9.99;base=.1*P;extra=.2*P
c,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,6,c);assert len(e)==1
print('Exactly 1% rejected; below 1% accepted: PASS')
# Descendant strength prevents a weak capital with a strong subordinate being absorbed.
owner,P,K,base,extra,c,h,clock,r,b,g,v=fixture()
P[g]=300;K=P+100;base=.1*P;extra=.2*P
c,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,5,c)
assert not e and owner[b]==b
print('Full descendant strength used: PASS')
# Disconnected/reformed link cannot inherit age, even within one year.
del h.parent[b];clock.sync(h,6);h.parent[b]=r;clock.sync(h,6)
assert clock.age(b,6)==0 and clock.age(b,10)==4
h.parent[b]=v;clock.sync(h,11);assert clock.age(b,11)==0
print('Secession, resubmission, changed direct overlord reset age: PASS')
# Multi-tile direct territories transfer in one event (existing capital capture path).
owner,P,K,base,extra,c,h,clock,r,b,g,v=fixture()
j=next(int(j) for j in m.neighbors[b] if j not in (r,g,v))
P[j]=1;K[j]=100
c,event=m.capture(owner,P,K,base,extra,b,j)
assert owner[j]==b
F,R,*_=m.allocation(owner);total=P.sum()
c,e,dk=m.annual_absorption(owner,P,K,base,extra,h,clock,5,c)
assert len(e)==1 and e[0]['acquired_tiles']==2 and owner[j]==r and owner[b]==r
Fn,Rn,*_=m.allocation(owner)
assert np.isclose(P.sum(),total) and np.isclose(F.sum(),Fn.sum()) and np.isclose(R.sum(),Rn.sum())
print('Multi-tile absorption via existing transfer: PASS')
# Regression with absorption disabled, then actual 10-year integrated run.
a=m.run(years=5,initial=(m.P0,m.K0),absorption=False)
b0=old.run(years=5,initial=(old.P0,old.K0))
for x,y in zip(a,b0):pd.testing.assert_frame_equal(x[y.columns],y,check_exact=True)
print('Disabled absorption exact regression: PASS')
aa,tt,bb,dd=m.run(years=10,initial=(m.P0,m.K0))
sub=dd[dd.action=='submission'];ab=dd[dd.action=='absorption']
actions=pd.concat([bb[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})])
assert not actions.duplicated(['year','actor']).any()
assert len(ab)>0 and (ab.subordination_years>=5).all() and (ab.ratio<.01).all()
assert (ab[['food_error','industry_error','food_K_error','population_error']].abs().max()<1e-8).all()
for yr,d in tt.groupby('year'):
 h=m.Hierarchy({int(r.owner):int(r.overlord) for r in d.itertuples() if r.overlord>0})
 assert len(d)==91 and all(h.root(int(r.owner))==r.root for r in d.itertuples())
assert (tt.population>=0).all()
res=aa[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=aa.population.iloc[-1]-aa.population.iloc[0]+aa.cumulative_deaths.iloc[-1]-aa.natural_increase.sum()
assert abs(cum)<1e-6
for df,name in [(aa,'annual'),(tt,'tiles'),(bb,'battles'),(dd,'diplomacy')]:df.to_csv(p/f'local_{name}.csv',index=False)
print('10-year:',len(bb),'wars',dd.action.value_counts().to_dict(),'spheres',aa.spheres.iloc[-1],'states',aa.states.iloc[-1], 'absorbed tiles',aa.absorbed_tiles.sum())
print('residuals',res.to_dict(),'cumulative',cum)

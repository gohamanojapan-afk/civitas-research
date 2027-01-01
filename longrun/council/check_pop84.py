"""Run in longrun after generating the legacy vote scenario."""
from pathlib import Path
exec(Path('council/year84.py').read_text().split('rows=[]')[0])
P=v.population.to_numpy()
c=next(c for c in plans if c[0]==10)
oo,hh,xx,zz,l=forecast(o,h,x,z,r,groups,c)
assert oo[10]==r
cost=(masks@l)/(masks@P)
assert np.allclose(10*cost,(masks@l)/w)
print('population, losses, rates',masks@P,masks@l,cost)
oo[10]=33
gain=(pre-risks(oo,hh,x,z)).sum(axis=0)
nw=np.array([xx[np.isin(oo,list(g))].sum() for g in groups.values()])
delta=(nw/nw.sum())/(w/w.sum())-1
print('grant 34',delta-10*cost+gain,delta-cost+gain)
for mode in ['vote','threat']:
    for pop in [None,P]:
        decide(o,h,x,z,r,84,set(),population=pop)
        print(mode,log[-1])

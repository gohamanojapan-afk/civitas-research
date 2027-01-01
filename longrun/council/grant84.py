"""Run from longrun after python council/run.py vote."""
from pathlib import Path
exec(Path('council/year84.py').read_text().split('rows=[]')[0])
c=next(c for c in plans if c[0]==10)
oo,hh,xx,zz,l=forecast(o,h,x,z,r,groups,c)
assert oo[10]==r and np.count_nonzero(oo!=o)==1
print('46 34 77',pre,w/w.sum())
for recipient in (45,33):
    f=oo.copy()
    f[10]=recipient
    after=risks(f,h,x,z)
    gain=(pre-after).sum(axis=0)
    print('recipient',recipient+1,'post risks',after,'net security',gain)
    for forces,loss in [(x,np.zeros_like(x)),(xx,l)]:
        nw=np.array([forces[np.isin(f,list(g))].sum() for g in groups.values()])
        share=nw/nw.sum()
        change=share/(w/w.sum())-1
        cost=masks@loss/w
        print('share',share,'change',change,'cost',cost,'utility',change-cost+gain)

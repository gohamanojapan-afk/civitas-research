"""From longrun, generate vote tables first (python council/run.py vote)."""
from pathlib import Path
exec(Path('council/year84.py').read_text().split('rows=[]')[0])
original=forecast
measure=danger
def flip(o,h,x,z,r,groups,c):
    if c[-2]/c[-1]>=1.30:
        return original(o,h,x,z,r,groups,c)
    j=c[0]
    assert o[j]==36 and j!=36
    owner=o.copy()
    owner[j]=r
    assert np.count_nonzero(owner!=o)==1
    return owner,h,x,z,np.zeros_like(x)
def evaluate(c):
    oo,hh,xx,zz,l=original(o,h,x,z,r,groups,c)
    f,hf,_,_,_=flip(o,h,x,z,r,groups,c)
    after=risks(f,hf,x,z)
    assert np.isfinite(after).all()
    gain=(pre-after).sum(axis=0)
    def rel(owners,forces):
        a=np.array([forces[np.isin(owners,list(b))].sum() for b in groups.values()])
        if c[-2]/c[-1]>=1.3:a[0]+=forces[o==36].sum()
        return (a/a.sum())/(w/w.sum())-1
    base=rel(oo,xx)-masks@l/w
    clean=rel(f,x)
    return after,base,clean,gain,np.array_equal(f,oo)
print('before',pre,'shares',w/w.sum())
for c in plans:
    if c[-2]/c[-1]>=1.30: continue
    after,base,clean,gain,same=evaluate(c)
    print(c[0]+1,'actual capture',same,'threat-only',base+gain,'full',clean+gain)
    if c[0]==10:
        print('after',after,'base',base,'clean',clean,'gain',gain,'population',x[10]*10)
        for scores in (base,base+gain,clean+gain):
            print('yes',w[scores>1e-10].sum()/w.sum())
for method in ('original','threat-only','full'):
    forecast=flip if method=='full' else original
    danger=measure
    if method=='threat-only':
        # Override only the danger term even when actual combat would lose.
        start=Path('council/run.py').read_text()
        body=start[start.index('def decide('):start.index('def meetings(')]
        exec(body.replace('danger(oo,hh,xx,zz,r,group)','danger(*flip(o,h,x,z,a,group,c)[:4],r,group)').replace('def decide(', 'def alternative('))
        alternative(o,h,x,z,r,84,set())
    else: decide(o,h,x,z,r,84,set())
    print(method,log[-1])
f,hf,*_=flip(o,h,x,z,r,groups,next(c for c in plans if c[0]==10))
v=split(hf,r)
print('neighbor owners',f[m.neighbors[10]]+1)
for a in [33,76]:
    route=m.routes(f,a,r,10,x,v)
    if route:
        ad,bd,_=route
        A,B=m.effective_strength(x,x,z[10],ad,bd)
        print('attacker',a+1,A,B,A/B,'defenders',np.flatnonzero(np.isfinite(bd))+1)

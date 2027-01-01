"""Run from longrun with OPENBLAS_NUM_THREADS=1 python council/run.py MODE.
Use vote_pop, threat_pop or security_pop for prewar population losses.
Unsuffixed names preserve the archived force-based experiments."""
from pathlib import Path
import sys,inspect
import numpy as np,pandas as pd
sys.path.insert(0,'faction_revision')
import civitas_faction_revision as m
mode=sys.argv[1]
out=Path('council')/mode
out.mkdir(exist_ok=True)
pop_loss=mode.endswith('_pop')
if pop_loss: mode=mode[:-4]
def save(data):
    for name,df in zip(['annual','tiles','battles','diplomacy'],data):
        df.to_csv(out/(name+'.csv'),index=False)
    a,t,b,d=data
    print(a.iloc[-1][['year','states','spheres','population','cumulative_deaths']],a.wars.sum(),a.independences.sum(),a.absorptions.sum(),a[a.spheres==1].year.min())
    print('errors',a.population_balance_error.abs().max(),a.soldier_balance_error.max(),a.migration_balance_error.abs().max())
args=dict(years=300,initial=(m.P0,m.K0),absorption_ratio=.1)
if mode=='old':
    data=m.run(**args)
    save(data)
    for name,df in zip(['annual','tiles','battles','diplomacy'],data):
        pd.testing.assert_frame_equal(pd.read_csv(out/(name+'.csv')),pd.read_csv('faction_sweep/pct10_'+name+'.csv'),check_dtype=False,rtol=1e-8,atol=1e-7)
    print('baseline OK')
    quit()
assert mode in ('vote','threat','security')
log=[]
def split(h,r):
    return m.Hierarchy({a:b for a,b in h.parent.items() if b!=r})
def roots(o,h):
    return np.array([h.root(a) for a in o])
def risk(o,h,x,z,targets=None):
    # strongest hostile root for each directly owned defending state
    g=roots(o,h); result=np.zeros(m.n)
    reach={a:np.isfinite(m.bfs(a,g==a)) for a in set(g) if x[a]>1e-12}
    for j in np.flatnonzero((m.adj&(g[:,None]!=g)).any(axis=1)):
        if targets is not None and o[j] not in targets:continue
        for a in set(g[m.neighbors[j]])-{g[j]}:
            if a not in reach or not reach[a][m.neighbors[j]].any():continue
            route=m.routes(o,a,o[j],j,x,h)
            if route is None:continue
            ad,bd,_=route
            A,B=m.effective_strength(x,x,z[j],ad,bd)
            result[o[j]]=max(result[o[j]],A/max(B,1e-10))
    return result
def danger(o,h,x,z,r,branches):
    v=split(h,r)
    if mode=='vote':return np.zeros(len(branches))
    targets=set().union(*branches.values())
    outside=risk(o,h,x,z,targets)
    # neutralize all but this council for internal threat
    inside=risk(o,v,x*np.isin(roots(o,v),list(branches)),z,targets)
    return np.array([max(outside[s] for s in group)+max(inside[s] for s in group)
                     for group in branches.values()])
old_assess=m.independence_assessment
def assess(o,x,z,h,r,s):
    result=old_assess(o,x,z,h,r,s)
    if result['eligible']:
        v=split(h,r); own=set(o[roots(o,v)==s])
        before=max(risk(o,h,x,z,own)[list(own)])
        after=max(risk(o,v,x,z,own)[list(own)])
        result.update(before=before,after=after,eligible=bool(after<=before+1e-10))
    return result
if mode=='security':m.independence_assessment=assess

# Return all eligible frontier proposals, optionally only for the sovereign's own lands.
src=inspect.getsource(m.select_target).replace('def select_target','def proposals').replace('submission_ratio=SUBMISSION_RATIO','direct=False').replace('reachable=np','if direct:subtree=owner==a\n    reachable=np').replace('am=np.where','if direct:ad[~subtree]=np.inf\n        am=np.where').replace('return None','return []').replace('return min(pool,key=lambda item:item[0])[1] if pool else None','return [t[1] for t in sorted(pool,key=lambda t:t[0])]')
src=src.replace("choice=(j,b", "anchor=min(np.flatnonzero(am>1e-12),key=lambda q:(ad[q],q))\n        choice=(j,b")
exec(src,m.__dict__)
def forecast(o,h,x,z,r,groups,plan):
    j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=plan
    oo=o.copy(); hh=m.Hierarchy(h.parent); xx=x.copy();zz=z.copy()
    loss=np.zeros(m.n)
    if Ae/Be>=1.3:
        hh.submit(h.root(b),r)
    else:
        win,_,loss,db,de,*_=m.fight(am,bm,z[j],j,ad,bd,anchor,r,True)
        xx-=loss+db;zz[j]-=de
        if win==1:
            oo[o==b if j==b else np.arange(m.n)==j]=r
            hh.prune(oo)
    return oo,hh,xx,zz,loss
def council_options(options,h):
    """Keep every war target and the first ranked demand per sovereign."""
    seen=set()
    result=[]
    for c in options:
        if c[-2]/c[-1]>=1.30:
            sovereign=h.root(c[1])
            if sovereign in seen:continue
            seen.add(sovereign)
        result.append(c)
    return result

def decide(o,h,x,z,r,y,used,direct=False,population=None):
    if r not in o or r in used:return None
    children=sorted(a for a,b in h.parent.items() if b==r)
    group={r:{r}}
    if not direct:
        for a in children:group[a]={s for s in set(o) if h.under(s,a)}
    members=set().union(*group.values())
    if members & used:return None
    options=m.proposals(o,r,x,z,h,direct)
    if not options:return None
    if len(group)==1:return options[0],members
    options=council_options(options,h)
    masks=np.array([np.isin(o,list(v)) for v in group.values()])
    w=masks@x
    # Use actual population at this decision, including prior casualties this year.
    denominator=w if population is None else masks@population
    def utility(a,c):
        oo,hh,xx,zz,loss=forecast(o,h,x,z,a,group,c)
        neww=np.array([xx[np.isin(oo,list(v))].sum() for v in group.values()])
        # Credit newly submitted tree to the proposer.
        if c[-2]/c[-1]>=1.3:
            neww[list(group).index(a)]+=xx[roots(o,h)==h.root(c[1])].sum()
        return (neww/neww.sum()-w/w.sum())/np.maximum(w/w.sum(),1e-9)-(masks@loss)/np.maximum(denominator,1e-9)-danger(oo,hh,xx,zz,r,group)
    u=np.array([utility(r,c) for c in options])
    fallback=-danger(o,h,x,z,r,group)
    # each branch forecasts its nearest own action, not simultaneous outcomes
    for i,a in enumerate(group):
        own=m.proposals(o,a,x,z,h,a==r)
        if own:fallback[i]=utility(a,own[0])[i]
    def tally(mat):
        best=mat.max(axis=0)
        prefer=abs(mat-best)<1e-10
        return prefer@(w*(prefer.sum(axis=0)==1))
    votes=tally(u)
    order=np.argsort(-votes,kind='stable')
    k=order[0]
    if len(order)>1 and 2*votes[k]<=votes.sum():
        top=order[:2]; run=tally(u[top])
        k=top[np.argmax(run)] if run[0]!=run[1] else top[np.argmax(u[top,0])]
    yes,no=tally(np.array([u[k],fallback]))
    passed=yes>no or (yes==no and u[k,0]>fallback[0])
    log.append(dict(year=y,leader=r+1,target=options[k][0]+1,branches=len(group),options=len(options),yes=yes,no=no,abstain=w.sum()-yes-no,passed=passed))
    return (options[k],members) if passed else None

def meetings(o,h,x,z,y,used,P):
    # Fix the agenda tree once a year; no second action after a change of allegiance.
    start=dict(h.parent)
    def process(a,direct=False):
        if a not in o or a in used:return
        ans=decide(o,h,x,z,a,y,used,direct,P if pop_loss else None)
        if ans:
            plan,members=ans
            assert not (used&members)
            used.update(members)
            yield a,plan
        elif not direct:
            parts=[a]+[s for s,b in start.items() if b==a]
            if len(parts)>1:
                for b in sorted(parts,key=lambda s:(x[o==s].sum(),s)):
                    yield from process(b,b==a)
    for r in sorted(set(o)-set(start),key=lambda a:(x[o==a].sum(),a)):
        yield from process(r)

source=inspect.getsource(m.run)
source=source[:source.index('  while True:')]+'''  for a,choice in meetings(owner,hierarchy,base,extra,y,used,P):
   cap=a
'''+source[source.index('   j,b,ad,bd,anchor'): ]
m.meetings=meetings
exec(source,m.__dict__)
save(m.run(**args))
pd.DataFrame(log).to_csv(out/'votes.csv',index=False)

"""Stage C: python council/internal.py check|run from longrun.
Same-level contests share the annual right. No third-party bargaining yet.
"""
from pathlib import Path
exec(Path('council/government.py').read_text().split("\nif action=='check':")[0])
out=Path('council/internal')
external=m.proposals
actions=[]

def change(h,a,b):
    if h.under(a,b) or h.parent.get(b)==a:return False
    h.parent[b]=a
    return True

def succession(h,o,a,b):
    # Preserve the sphere after loss of an internal capital. If the superior
    # falls, promote the victorious child into its place before moving siblings.
    if b not in o:
        if h.under(a,b):
            assert h.parent[a]==b
            del h.parent[a]
            if b in h.parent:h.parent[a]=h.parent[b]
        for s,p in list(h.parent.items()):
            if p==b:h.parent[s]=a
    h.prune(o)
    for s in h.parent:h.root(s)

def proposals(o,a,x,z,h,direct=False):
    choices=external(o,a,x,z,h,direct)
    # Direct means the seat's own contingent after delegation; a full
    # government competes against peers in its superior council.
    seat=a if direct else h.parent.get(a)
    if seat is None:return choices
    peers={seat}|{s for s,p in h.parent.items() if p==seat}
    v=split(h,seat)
    # Detach the home branch from its superior too. Neutral territory
    # outside each branch cannot carry internal armies.
    v.parent.pop(seat,None)
    g=roots(o,v)
    mine=g==a
    if x[a]<=1e-12:return choices
    border=m.adj @ (mine & np.isfinite(m.bfs(a,mine)))
    for j in np.flatnonzero(border & np.isin(g,list(peers-{a}))):
        b=o[j]
        route=m.routes(o,a,b,j,x,v)
        if route is None:continue
        ad,bd,anchor=route
        am=np.where(np.isfinite(ad),x,0.)
        bm=np.where(np.isfinite(bd),x,0.)
        assert not np.any(am[~mine]) and not np.any(bm[g!=g[j]])
        A,B=m.effective_strength(am,bm,z[j],ad,bd)
        if A<=B or B<=0:continue
        if A/B>=1.30 and (h.under(a,b) or h.parent.get(b)==a):continue
        choices.append((j,b,ad,bd,anchor,am,bm,am.sum(),bm.sum()+z[j],A,B))
    return sorted(choices,key=lambda c:(c[2][a],c[-1],c[0]))
m.proposals=proposals

def recipient(h,a,b):
    return b if h.root(a)==h.root(b) else h.root(b)

def mobilize(o,h,a,plan,members,y):
    j,b,_,_,_,am,bm,*_=plan
    assert not (set(o[am>0])-members) and not np.any((am>0)&(bm>0))
    actions.append(dict(year=y,attacker=a+1,defender=b+1,tile=j+1,
        internal=h.root(a)==h.root(b),demand=plan[-2]/plan[-1]>=1.3,
        members=' '.join(str(s+1) for s in sorted(members))))

# Apply the same transfer in forecasts and execution. Reassign a defecting
# subtree's voting mass once, including when it was another voting branch.
for old,new in [
 ('hh.submit(h.root(b),r)','assert change(hh,r,recipient(h,r,b))'),
 ('            hh.prune(oo)','''            if h.root(r)==h.root(b):succession(hh,oo,r,b)
            else:hh.prune(oo)'''),
 ('def council_options(options,h):','def council_options(options,h,a):'),
 ('sovereign=h.root(c[1])','sovereign=recipient(h,a,c[1])'),
 ('if allowed(c,main)],h)','if allowed(c,main)],h,r)'),
 ('            neww[list(group).index(a)]+=xx[roots(o,h)==h.root(c[1])].sum()','''            target=recipient(h,a,c[1])
            moved=np.array([h.under(s,target) for s in o])
            neww-=masks@np.where(moved,xx,0.)
            neww[list(group).index(a)]+=xx[moved].sum()'''),
 ('            used.update(members)','            mobilize(o,h,a,plan,members,y)\n            used.update(members)'),
 ('if a not in o or a in used:return','if a not in o or a in used or h.parent.get(a)!=start.get(a):return')]:
    ballot=patch(ballot,old,new)
exec(ballot)
m.meetings=meetings
m.change=change;m.succession=succession
for old,new in [
 ('   if new and (not np.isfinite(ad[cap])','   internal=hierarchy.root(a)==hierarchy.root(b)\n   if new and (not np.isfinite(ad[cap])'),
 ('    if hierarchy.submit(target_root,a):','''    if internal:
     assert change(hierarchy,a,b)
     realignment_count+=1
    if internal or hierarchy.submit(target_root,a):'''),
 ('action="submission"','action="realignment" if internal else "submission"'),
 ('   assert hierarchy.root(a)!=hierarchy.root(b)','   assert internal or hierarchy.root(a)!=hierarchy.root(b)'),
 ('    hierarchy.prune(owner)','    if internal:succession(hierarchy,owner,a,b)\n    else:hierarchy.prune(owner)'),
 ('battles.append(dict(year=y,','battles.append(dict(year=y,internal=internal,'),
 ('  record(y,wars,','  if any(e["year"]==y and e["internal"] for e in actions):stability.last_change=y\n  record(y,wars,')]:
    source=patch(source,old,new)
m.actions=actions
exec(source,m.__dict__)

if action=='check':
    h=m.Hierarchy({1:0,2:0,3:2,4:0})
    assert not change(h,3,0) and not change(h,0,1)
    assert change(h,1,2) and h.under(3,1)
    succession(h,np.array([1,2,3,4]),1,0)
    assert h.root(4)==h.root(3)==1
    o=np.arange(m.n);x=np.ones(m.n);z=2*x
    h=m.Hierarchy({s:0 for s in range(1,m.n)})
    a=1;b=next(i for i in m.neighbors[a] if i!=0)
    for ratio in (1.,1.15,1.31):
        x[a]=ratio*3/m.distance_weight(1)
        pool=[c for c in proposals(o,a,x,z,h) if c[0]==b]
        if ratio==1:assert not pool;continue
        c,=pool
        assert np.count_nonzero(c[5])==np.count_nonzero(c[6])==1
        assert (c[-2]/c[-1]>=1.3)==(ratio>1.3)
    args['years']=5
data=m.run(**args)
a,t,b,d=data
act=pd.DataFrame(actions)
assert a.filter(regex='balance_error').abs().max().max()<1e-7
for y,rows in act.groupby('year'):
    ids=' '.join(rows.members).split()
    assert len(ids)==len(set(ids))
assert len(b)==(~act.demand).sum()
assert (d.action=='realignment').sum()==(act.internal & act.demand).sum()
print(act.groupby(['internal','demand']).size(),sum(e['changed'] for e in elections))
if action=='run':
    out.mkdir(exist_ok=True)
    save(data)
    for name,rows in [('votes',log),('elections',elections),('actions',actions)]:
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)

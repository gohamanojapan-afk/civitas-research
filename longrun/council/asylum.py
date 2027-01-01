"""Stage D3. From longrun: python council/asylum.py check|run.
Third-party applications after mediation, before resolving binding demands.
"""
from pathlib import Path
exec(Path('council/peace.py').read_text().split("\nif action=='check':")[0])
out=Path('council/asylum')
reviews=[]

def exposure(o,x,z,v,targets):
    """Max hostile ratio against client tiles; actual reachable subtree armies."""
    g=roots(o,v)
    high=0.
    for j in np.flatnonzero(targets & (m.adj & (g[:,None]!=g)).any(axis=1)):
        attackers=set()
        for k in m.neighbors[j]:
            if g[k]==g[j]:continue
            s=o[k];attackers.add(s)
            while s in v.parent:
                s=v.parent[s];attackers.add(s)
        for s in sorted(attackers):
            rt=m.routes(o,s,o[j],j,x,v)
            if rt is None:continue
            A,B=m.effective_strength(x,x,z[j],*rt[:2])
            high=max(high,m.strength_ratio(A,B))
    return high

def rank(candidates):
    # Keep current status if safe. Otherwise prefer a safe seat with
    # a larger local vote. Without safe options minimize worst exposure.
    stay=candidates[0]
    if stay['risk']<=1:return stay
    safe=[c for c in candidates if c['risk']<=1 and c['accepted']]
    if safe:return min(safe,key=lambda c:(-c['vote'],c['risk'],c['patron']))
    return min((c for c in candidates if c['accepted']),key=lambda c:c['risk'])

def examine(o,h,x,z,a,plan,y):
    j,b=plan[:2]
    inside=h.root(a)==h.root(b)
    if inside:
        seat=a if h.under(b,a) else h.parent[a]
        v=political_split(h,seat);v.parent.pop(seat,None)
        peers=set(blocs(o,h,seat,protected))
        client=b
    else:
        v=m.Hierarchy(h.parent);client=h.root(b)
    g=roots(o,v)
    own=np.array([v.under(s,client) for s in o])
    force=x[own].sum()
    initial=exposure(o,x,z,v,own)
    choices=[dict(kind='stay',patron=0,risk=initial,vote=1.,accepted=True)]
    border=m.adj@own
    # Other sovereigns outside, fellow political branches inside. Require a
    # land link from the prospective patron's seat to the applicant's capital.
    pool=set(g[border])-{g[j],g[a]}
    if inside:pool &= peers
    for s in [a]+sorted(pool):
        if v.under(s,client):continue
        allied=g==g[s]
        if s!=a and not np.isfinite(m.bfs(s,allied|own)[client]):continue
        t=m.Hierarchy(v.parent)
        t.parent[client]=s
        assert t.root(client)==v.root(s)
        risk=exposure(o,x,z,t,own)
        # A new direct peer votes at the receiving seat. Home protection
        # instead grants a vote in the home caucus.
        local=np.array([v.under(q,s) for q in o])
        vote=force/max(force+x[local].sum(),1e-12)
        accepted=True
        if s!=a:
            before=exposure(o,x,z,v,allied)
            after=max(risk,exposure(o,x,z,t,allied))
            accepted=bool(force>0 and after<=max(1.,before)+1e-10)
        choices.append(dict(kind='demand' if s==a else 'third',patron=int(s)+1,
                            risk=risk,vote=vote,accepted=accepted))
    best=rank(choices)
    for c in choices:
        reviews.append(dict(year=y,attacker=a+1,client=client+1,tile=j+1,
                            internal=inside,selected=c is best,**c))
    return best,client

def apply_choice(o,h,client,s):
    assert not h.under(s,client)
    if h.parent.get(client)==s:
        protected[client]=s
    else:
        protected.pop(client,None)
        assert change(h,s,client)
    assert h.root(client)==h.root(s)

base_meetings=meetings
def negotiate(o,h,x,z,y,used,P):
    for a,plan,cap in base_meetings(o,h,x,z,y,used,P):
        if plan is None or plan[-2]/plan[-1]<1.3:
            yield a,plan,cap
            continue
        best,client=examine(o,h,x,z,a,plan,y)
        act=actions[-1];act['decision']=best['kind']
        if best['kind']=='demand':
            yield a,plan,cap
        elif best['kind']=='third':
            s=best['patron']-1
            snapshot=(o.copy(),x.copy(),z.copy(),P.copy())
            apply_choice(o,h,client,s)
            assert all(np.array_equal(u,w) for u,w in zip(snapshot,(o,x,z,P)))
            act['peace']=True
            yield a,None,dict(asylum=True,chair=s+1,defender=client+1,
                              after=best['risk'],protected=False)
        else:
            # Rejection resolves the threat as combat, not a free second order.
            act['demand']=False
            cap=a
            if len(act['members'].split())>1:
                cap=log[-1]['leader']-1
            if plan[5][cap]<=1e-12:
                act['peace']=True
                yield a,None,dict(refused=True,chair=a+1,defender=client+1,
                                  after=best['risk'],protected=False)
            else:yield a,plan,cap

m.meetings=negotiate
source=patch(source,"action='protection' if row['protected'] else 'peace'",
 "action='asylum' if row.get('asylum') else 'refusal' if row.get('refused') else 'protection' if row['protected'] else 'peace'")
source=patch(source,'   if strength_ratio(Ae,Be)>=submission_ratio:',
 '   if strength_ratio(Ae,Be)>=submission_ratio and actions[-1].get("decision")!="stay":')
source=patch(source,'   assert 1<strength_ratio(Ae,Be)<submission_ratio',
 '   assert 1<strength_ratio(Ae,Be)<submission_ratio or actions[-1].get("decision")=="stay"')
exec(source,m.__dict__)

if action=='check':
    o=np.arange(m.n);h=m.Hierarchy({2:1,3:2})
    apply_choice(o,h,2,0)
    assert h.under(3,0) and not h.under(3,1)
    assert h.parent[3]==2
    opts=[dict(risk=r,vote=w,patron=i,accepted=True) for i,(r,w) in enumerate([(2,1),(.3,.2),(.8,.4)])]
    assert rank(opts)==opts[2]
    opts[2]['accepted']=False
    assert rank(opts)==opts[1]
    opts[0]['risk']=1
    assert rank(opts)==opts[0]
    print('ranking and subtree tests OK')
else:
    data=m.run(**args)
    a,t,b,d=data
    act=pd.DataFrame(actions);v=pd.DataFrame(reviews)
    assert a.filter(regex='balance_error').abs().max().max()<1e-7
    for year,f in act.groupby('year'):
        ids=' '.join(f.members).split()
        assert len(ids)==len(set(ids))
    assert len(b)==(~act.demand & ~act.peace).sum()
    assert len(v[v.selected])==act.decision.notna().sum()
    assert (d.action=='asylum').sum()==(act.decision=='third').sum()
    assert (d.action=='realignment').sum()==(act.internal & (act.decision=='demand')).sum()
    out.mkdir(exist_ok=True)
    save(data)
    for key,rows in [('votes',log),('elections',elections),('actions',actions),('mediation',records),('mandates',history),('reviews',reviews)]:
        pd.DataFrame(rows).to_csv(out/(key+'.csv'),index=False)
    print(v[v.selected].groupby(['internal','kind']).size(),d.action.value_counts())

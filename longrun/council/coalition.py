"""Stage E. From longrun: python council/coalition.py check|run.
Only the annual fragmentation rule changes. At most one breakaway per old root.
"""
from pathlib import Path
exec(Path('council/asylum.py').read_text().split("\nif action=='check':")[0])
out=Path('council/coalition')
attempts=[];talks=[]
from functools import lru_cache
@lru_cache(maxsize=24000)
def distances(j,mask):
    return m.bfs(j,np.frombuffer(mask,dtype=bool))
def connected(j,mask):
    return np.isfinite(distances(int(j),mask.tobytes())) & mask

def prefer(stay,join,old_vote,new_vote):
    return join<=1 and (stay>1 or new_vote>old_vote+1e-12 or
                        (abs(old_vote-new_vote)<=1e-12 and join<stay-1e-12))

def fragment(o,x,z,h,y):
    events=[]
    for r in sorted(set(o)-set(h.parent)):
        kids=[s for s,p in h.parent.items() if p==r]
        if not kids:continue
        masks={s:np.array([h.under(q,s) for q in o]) for s in kids+[r]}
        w={s:x[v].sum() for s,v in masks.items()}
        order=sorted(kids,key=lambda s:(-w[s],s))
        for lead in order:
            if w[lead]<=1e-12:continue
            v=m.Hierarchy(h.parent);del v.parent[lead]
            team=masks[lead].copy();joined=[]
            while True:
                reach=connected(lead,team)
                border=m.adj@reach
                for c in order:
                    if c==lead or c in joined or w[c]<=1e-12:continue
                    if not (border & masks[c]).any():continue
                    union=team|masks[c]
                    if not connected(lead,union)[c]:continue
                    alt=m.Hierarchy(v.parent);alt.parent[c]=lead
                    stay=exposure(o,x,z,v,masks[c])
                    join=exposure(o,x,z,alt,masks[c])
                    old_vote=w[c]/max(x[masks[r]&~team].sum(),1e-12)
                    new_vote=w[c]/max(x[union].sum(),1e-12)
                    yes=prefer(stay,join,old_vote,new_vote)
                    talks.append(dict(year=y,root=r+1,leader=lead+1,invitee=c+1,
                        stay=stay,join=join,old_vote=old_vote,new_vote=new_vote,yes=yes))
                    if yes:
                        joined.append(c);team=union;v=alt
                        break
                else:break
            risk=exposure(o,x,z,v,team)
            ok=risk<=1
            attempts.append(dict(year=y,root=r+1,leader=lead+1,followers=' '.join(str(i+1) for i in joined),risk=risk,success=ok))
            if not ok:continue
            assert np.array_equal(roots(o,v)==lead,team)
            assert all(connected(lead,team)[c] for c in joined)
            h.parent.clear();h.parent.update(v.parent)
            for s in [lead]+joined:
                protected.pop(s,None)
                events.append(dict(year=y,action='independence',phase='annual_prewar',
                     overlord=r+1,target=s+1,trigger_faction=lead+1,trigger_ratio=risk,
                     role='initiator' if s==lead else 'follower',faction_tiles=int(masks[s].sum())))
            break
    if y%25==0:print('year',y,'attempts',len(attempts),flush=True)
    return events
m.annual_fragmentation=fragment

def geography(t):
    rows=[]
    for y,f in t.groupby('year'):
        g=f.sort_values('tile').root.to_numpy()-1
        lost=sum(int(((g==r)&~connected(r,g==r)).sum()) for r in set(g))
        rows.append(dict(year=y,disconnected=lost,spheres=len(set(g))))
    return pd.DataFrame(rows)

if action=='check':
    t=pd.read_csv('council/asylum/tiles.csv').query('year==297').sort_values('tile')
    o=t.owner.values-1;x=t.population.values*.1
    h=m.Hierarchy({a-1:b-1 for a,b in zip(t.owner,t.overlord) if b})
    prev=dict(h.parent)
    fragment(o,x,2*x,h,298)
    print([v for v in talks if v['root']==78])
    print([v for v in attempts if v['root']==78])
    assert h.parent.get(30)==77
    assert all(h.parent.get(c)==77 for c in (32,47))
    assert prefer(1,1,.1,.2) and not prefer(.8,1.1,.1,.2)
    # Only a chain 1-2-3 is populated; isolated fourth child cannot join.
    o=np.full(m.n,90);o[:3]=np.arange(3);o[89]=89
    x=np.zeros(m.n);x[:3]=[6,4,3];x[89]=1;x[90]=10
    h=m.Hierarchy({0:90,1:90,2:90,89:90})
    assert not m.adj[0,2] and m.adj[1,2]
    ev=fragment(o,x,100*x,h,1)
    print(ev)
    assert h.parent[1]==h.parent[2]==0 and h.parent[89]==90
else:
    data=m.run(**args)
    a,t,b,d=data
    assert a.filter(regex='balance_error').abs().max().max()<1e-7
    for year,f in pd.DataFrame(actions).groupby('year'):
        ids=' '.join(f.members).split()
        assert len(ids)==len(set(ids))
    assert (d.action=='independence').sum()==a.independences.sum()
    assert len(b)==sum(not r['demand'] and not r['peace'] for r in actions)
    out.mkdir(exist_ok=True)
    save(data)
    for key,rows in [('votes',log),('elections',elections),('actions',actions),('mediation',records),('mandates',history),('reviews',reviews),('attempts',attempts),('talks',talks),('geography',geography(t)),('control_geo',geography(pd.read_csv('council/asylum/tiles.csv')))]:
        pd.DataFrame(rows).to_csv(out/(key+'.csv'),index=False)

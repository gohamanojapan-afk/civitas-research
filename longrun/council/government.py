"""Stage B. From longrun: python council/government.py [check|run].
Reuse the threat council with all-threat independence and separate government seats.
"""
import sys
from pathlib import Path
action=sys.argv[1] if len(sys.argv)>1 else 'check'
assert action in ('check','run')
sys.argv[1:]=['threat']
exec(Path('council/all_threats.py').read_text().split('\nif check:\n')[0])
out=Path('council/government')
elections=[]
offices={}

def elect(o,h,x,y):
    """G<seat> is permanent while the seat exists. Delegate up the winning path."""
    previous=offices.copy()
    offices.clear()
    def seat(r):
        if r in offices:return offices[r]
        weights={r:x[o==r].sum()}
        for a in sorted(s for s,p in h.parent.items() if p==r):
            weights[a]=seat(a)[2]
        winner=min(weights,key=lambda s:(-weights[s],s))
        head=r if winner==r else offices[winner][1]
        offices[r]=(winner,head,sum(weights.values()))
        if len(weights)>1:
            elections.append(dict(year=y,government=f'G{r+1}',seat=r+1,branch=winner+1,
                head=head+1,changed=r in previous and previous[r][1]!=head,
                share=weights[winner]/offices[r][2] if offices[r][2] else 0))
        return offices[r]
    for r in sorted(set(o)):seat(r)

def chair(r,group):
    branch,head,_=offices[r]
    if head in group.get(branch,()):return branch,head
    return r,r  # acting chair if the elected state disappeared during this year


def tie_choice(u,top,i):
    return top[np.argmax(u[top,i])]

def ratify(yes,no,u,fallback,i):
    return yes>no or (yes==no and u[i]>fallback[i])

# Keep the existing ballot, routing and acquisition rules. Attach the actual
# commander to both the forecast and the execution, never to land ownership.
def patch(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)

ballot=Path('council/run.py').read_text()
ballot=ballot[ballot.index('def forecast('):ballot.index('source=inspect.getsource(m.run)')]
for old,new in [
 ('r,groups,plan):','r,groups,plan,main):'),
 ('anchor,r,True)','anchor,main,True)'),
 ('    options=council_options(options,h)','''    branch,main=chair(r,group)
    ihead=list(group).index(branch)
    def allowed(c,cap):
        return c[-2]/c[-1]>=1.30 or c[5][cap]>1e-12
    options=council_options([c for c in options if allowed(c,main)],h)
    if not options:return None'''),
 ('def utility(a,c):','def utility(a,c,cap):'),
 ('a,group,c)','a,group,c,cap)'),
 ('utility(r,c) for','utility(r,c,main) for'),
 ('        if own:fallback[i]=utility(a,own[0])[i]','''        cap=a if a==r else (offices[a][1] if offices[a][1] in group[a] else a)
        own=[c for c in own if allowed(c,cap)]
        if own:fallback[i]=utility(a,own[0],cap)[i]'''),
 ('top[np.argmax(u[top,0])]','tie_choice(u,top,ihead)'),
 ('yes>no or (yes==no and u[k,0]>fallback[0])','ratify(yes,no,u[k],fallback,ihead)'),
 ('leader=r+1','government=f"G{r+1}",leader=main+1,chair_branch=branch+1'),
 ('    start=dict(h.parent)','    elect(o,h,x,y)\n    start=dict(h.parent)'),
 ('            yield a,plan','''            cap=a
            if not direct and len(members)>1 and plan[-2]/plan[-1]<1.3:
                cap=log[-1]['leader']-1
                assert cap in members and plan[5][cap]>1e-12
            yield a,plan,cap''')]:
    ballot=patch(ballot,old,new)
exec(ballot)
m.meetings=meetings
source=patch(source,'for a,choice in meetings(owner,hierarchy,base,extra,y,used,P):\n   cap=a',
             'for a,choice,cap in meetings(owner,hierarchy,base,extra,y,used,P):')
m.elections=elections
source=patch(source,'  record(y,wars,','  if any(e["changed"] and e["year"]==y for e in reversed(elections)):stability.last_change=y\n  record(y,wars,')
exec(source,m.__dict__)

if action=='check':
    o=np.arange(4);h=m.Hierarchy({1:0,2:1,3:0})
    x=np.array([5.,3.,4.,2.])
    elect(o,h,x,1)
    assert offices[0]==(1,2,14) and offices[1]==(2,2,7)
    assert chair(0,{0:{0},1:{1,2},3:{3}})==(1,2)
    u=np.array([[1.,0.],[0.,1.]])
    assert tie_choice(u,np.array([0,1]),1)==1
    assert ratify(1,1,u[1],u[0],1) and not ratify(1,1,u[1],u[0],0)
    elect(o,h,np.array([7.,4.,3.,2.]),2)
    assert offices[0][:2]==(0,0) and offices[1][:2]==(1,1)
    assert np.array_equal(o,np.arange(4)) and h.parent=={1:0,2:1,3:0}
    offices.clear();elections.clear()
    args['years']=5
data=m.run(**args)
a,t,b,d=data
assert a.filter(regex='balance_error').abs().max().max()<1e-7
print('elections',len(elections),'changed',sum(e['changed'] for e in elections))
if action=='run':
    out.mkdir(exist_ok=True)
    save(data)
    pd.DataFrame(log).to_csv(out/'votes.csv',index=False)
    pd.DataFrame(elections).to_csv(out/'elections.csv',index=False)

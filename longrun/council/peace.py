"""D2. From longrun run python council/peace.py run (or check).
A deterred challenge spends its annual right. Administrative fragmentation
and absorption stay unchanged. A home mandate expires if its link breaks.
"""
from pathlib import Path
def section(name,start,end):
    s=Path('council/'+name+'.py').read_text()
    return s[s.index(start):s.index(end,s.index(start))]

exec(section('mediation','from pathlib import Path','def mediate('))
out=Path('council/peace')
protected={}
home={}
history=[]
def clean(h):
    for c,p in list(protected.items()):
        if h.parent.get(c)!=p:del protected[c]

def political_split(h,r):
    return m.Hierarchy({a:b for a,b in h.parent.items() if b!=r or protected.get(a)==r})

def groups(o,h,r,direct):
    g=blocs(o,h,r,protected)
    if not direct:return g
    return {r:{r},**{c:{s for s in g[r] if h.under(s,c)}
                     for c,p in h.parent.items() if p==r and protected.get(c)==r}}

def elect(o,h,x,y):
    clean(h)
    previous=offices.copy()
    offices.clear();home.clear()
    def visit(r):
        kids=[s for s,p in h.parent.items() if p==r]
        for s in kids:visit(s)
        outer,inner=councils(o,h,x,r,protected)
        k=strongest(inner)
        home[r]=(k,r if k==r else offices[k][1])
        winner=strongest(outer)
        head=home[r][1] if winner==r else offices[winner][1]
        total=sum(outer.values())
        offices[r]=(winner,head,total)
        if kids:
            elections.append(dict(year=y,government=f'G{r+1}',seat=r+1,branch=winner+1,
                head=head+1,changed=r in previous and previous[r][1]!=head,
                share=outer[winner]/total if total else 0,home_head=home[r][1]+1))
        for c in inner.keys()-{r}:
            history.append(dict(year=y,seat=r+1,client=c+1,outer_vote=0,
                inner_share=inner[c]/sum(inner.values()),home_share=outer[r]/total))
    for r in sorted(set(o)-set(h.parent)):visit(r)

def speaker(r,g,direct):
    k,a=home[r] if direct else offices[r][:2]
    return (k,a) if a in g.get(k,()) else (r,r)

# The political partition is used for internal threats. Formal secession
# continues to test administrative relationships, as in the control.
exec(section('run','def danger(','old_assess=').replace('v=split(h,r)','v=political_split(h,r)'))
exec(section('run','src=inspect.getsource(m.select_target)','exec(src,m.__dict__)'))
m.home_mask=lambda o,h,a: np.isin(o,list(blocs(o,h,a,protected)[a]))
exec(src.replace('def proposals','def home_external').replace('if direct:subtree=owner==a','if direct:subtree=home_mask(owner,hierarchy,a)'),m.__dict__)
external=m.home_external
exec(section('internal','def proposals(','m.proposals=proposals').replace(
 'v=split(h,seat)','v=political_split(h,seat)').replace(
 '    peers=', '    if not direct and protected.get(a)==seat:return choices\n    peers='))
m.proposals=proposals
med=section('mediation','def mediate(','def test()')
med=med.replace('seat,{})','seat,protected)').replace('seat,c,p,{})','seat,c,p,protected)')
med=patch(med,"        return rec\n    rec['result']='peace'", """        if rec['result'] in ('war','demand'):rec['revised']=revised
        return rec
    rec['result']='peace'""")
exec(med)

ballot=ballot[:ballot.index('def meetings(')]
ballot=ballot[:ballot.index('    children=')]+'''    group=groups(o,h,r,direct)
'''+ballot[ballot.index('    members='):]
ballot=patch(ballot,'branch,main=chair(r,group)','branch,main=speaker(r,group,direct)')
ballot=patch(ballot,'government=f"G{r+1}"','government=("H" if direct else "G")+str(r+1)')
ballot=patch(ballot,'        own=m.proposals(o,a,x,z,h,a==r)','''        if direct:
            own=plain(o,a,x,z,h,True)
        else:
            own=m.proposals(o,a,x,z,h,a==r)''')
ballot=patch(ballot,'cap=a if a==r else','cap=(home[r][1] if not direct and home[r][1] in group[r] else r) if a==r else')
plain=globals().get('plain')
exec(section('run','src=inspect.getsource(m.select_target)','exec(src,m.__dict__)'))
exec(src.replace('def proposals','def plain'),m.__dict__)
plain=m.plain
exec(ballot)

def meetings(o,h,x,z,y,used,P):
    elect(o,h,x,y)
    start=dict(h.parent)
    def process(a,direct=False,solo=False):
        clean(h)
        if a not in o or a in used or h.parent.get(a)!=start.get(a):return
        if solo:
            plans=plain(o,a,x,z,h,True)
            ans=(plans[0],{a}) if plans else None
        else:ans=decide(o,h,x,z,a,y,used,direct)
        if ans is None:
            if solo:return
            parts=list(groups(o,h,a,direct))
            if len(parts)>1:
                for s in sorted(parts,key=lambda s:(x[o==s].sum(),s)):
                    yield from process(s,s==a,direct and s==a)
            elif not direct and len(groups(o,h,a,True))>1:
                yield from process(a,True)
            return
        plan,members=ans
        assert not used.intersection(members)
        cap=a if len(members)==1 else log[-1]['leader']-1
        used.update(members)
        mobilize(o,h,a,plan,members,y)
        act=actions[-1];act['peace']=False
        if act['internal']:
            seat=a if h.under(plan[1],a) else h.parent[a]
            row=mediate(o,h,x,z,seat,a,plan,cap,offices[seat][0])
            plan=row.pop('revised',plan)
            records.append(dict(year=y,**row))
            act['demand']=plan[-2]/plan[-1]>=1.30
            if row['result']=='peace':
                act['peace']=True
                if row['protected']:
                    c=row['defender']-1;p=row['chair']-1
                    hh,pp=grant(o,h,seat,c,p,protected)
                    h.parent.clear();h.parent.update(hh.parent)
                    protected.clear();protected.update(pp)
                yield a,None,row
                return
        if plan[-2]/plan[-1]>=1.30:cap=a
        assert plan[5][cap]>1e-12
        yield a,plan,cap
    for r in sorted(set(o)-set(start),key=lambda a:(x[o==a].sum(),a)):
        yield from process(r)

m.meetings=meetings
m.protection=protected
source=patch(source,'   j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=choice','''   if choice is None:
    row=cap
    diplomacy.append(dict(year=y,action='protection' if row['protected'] else 'peace',
        overlord=row['chair'],target=row['defender'],challenger=a+1,ratio=row['after']))
    clock.sync(hierarchy,y)
    stability.observe(owner,hierarchy,y)
    continue
   j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=choice''')
exec(source,m.__dict__)
if action=='check':
    o=np.arange(4);h=m.Hierarchy({1:0,2:0,3:2})
    protected[2]=0
    elect(o,h,np.array([30,35,20,15]),1)
    assert offices[0]==(0,2,100)
    assert groups(o,h,0,False)=={0:{0,2,3},1:{1}}
    assert groups(o,h,0,True)=={0:{0},2:{2,3}}
    assert political_split(h,0).root(3)==0
    del h.parent[2];clean(h);assert not protected
    print('home mandate OK')
else:
    data=m.run(**args)
    a,t,b,d=data
    assert a.filter(regex='balance_error').abs().max().max()<1e-7
    act=pd.DataFrame(actions)
    for year,f in act.groupby('year'):
        ids=' '.join(f.members).split()
        assert len(ids)==len(set(ids))
    assert len(b)==(~act.demand & ~act.peace).sum()
    assert (d.action=='realignment').sum()==(act.internal & act.demand & ~act.peace).sum()
    out.mkdir(exist_ok=True)
    save(data)
    for key,rows in [('votes',log),('elections',elections),('actions',actions),('mediation',records),('mandates',history)]:
        pd.DataFrame(rows).to_csv(out/(key+'.csv'),index=False)
    print(pd.DataFrame(records).result.value_counts())

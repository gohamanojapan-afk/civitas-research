"""Stage D1. From longrun: python council/mediation.py check|run.
One-event counterfactuals on the stage C trajectory, not a changed history.
"""
from pathlib import Path
from io import StringIO
exec(Path('council/internal.py').read_text().split("\nif action=='check':")[0])
records=[]

def blocs(o,h,seat,protection):
    children={a for a,p in h.parent.items() if p==seat}
    groups={a:set() for a in children|{seat} if protection.get(a)!=seat}
    groups.setdefault(seat,set())
    for state in set(o):
        if not h.under(state,seat):continue
        a=state
        while a!=seat and h.parent[a]!=seat:a=h.parent[a]
        groups[seat if protection.get(a)==seat else a].add(state)
    return groups

def grant(o,h,seat,c,patron,protection):
    hh=m.Hierarchy(h.parent);p=protection.copy()
    assert h.parent[c]==seat and not h.under(patron,c)
    if patron==seat:p[c]=seat
    else:
        p.pop(c,None)
        assert change(hh,patron,c)
    assert all(h.root(i)==hh.root(i) for i in set(o))
    return hh,p

def councils(o,h,x,seat,p):
    g=blocs(o,h,seat,p)
    def weight(states):return float(x[np.isin(o,list(states))].sum())
    outer={a:weight(v) for a,v in g.items()}
    inner={seat:weight({seat})}
    for a,parent in p.items():
        if parent==seat and h.parent.get(a)==seat:
            inner[a]=weight({s for s in g[seat] if h.under(s,a)})
    assert np.isclose(sum(inner.values()),outer[seat])
    return outer,inner

def strongest(w):return min(w,key=lambda a:(-w[a],a))

def outcome(o,x,g,a,c,plan,cap):
    j,b,ad,bd,anchor,am,bm,_,_,A,B=plan
    masks={s:np.isin(o,list(states)) for s,states in g.items()}
    left=x.copy()
    if A/B>=1.3:
        taken=masks[c]
    else:
        win,_,da,db,*_=m.fight(am,bm,max(0.,plan[8]-bm.sum()),j,ad,bd,anchor,cap,True)
        left-=da+db
        taken=(o==b if j==b else np.arange(m.n)==j) & (win==1)
    w={s:float(left[mask].sum()) for s,mask in masks.items()}
    w[a]+=left[taken].sum();w[c]-=left[taken].sum()
    return w

def mediate(o,h,x,z,seat,a,plan,cap,chair_id):
    g=blocs(o,h,seat,{})
    j,b,ad,bd,anchor,am,bm,_,_,A,B=plan
    c=next(s for s in g if b in g[s])
    p=chair_id
    rec=dict(seat=seat+1,chair=p+1,attacker=a+1,defender=c+1,tile=j+1,
             before=A/B,after=A/B,result='party',protected=False)
    if p not in g or p in (a,c):return rec
    # Only a whole peer can enter protection; never move a superior below itself.
    rec['result']='not_peer'
    if c==seat or b!=c:return rec
    w,_=councils(o,h,x,seat,{})
    rec['result']='no_lead_change'
    if strongest(w)!=p or strongest(outcome(o,x,g,a,c,plan,cap))==p:return rec
    # Joint territory, same travel and troop rules as the original battle.
    allowed=np.isin(o,list(g[c]|g[p]))
    joint=m.bfs(j,allowed)
    joint[~allowed]=np.inf
    reinf=np.where(np.isfinite(joint),x,0.)
    assert not np.any((am>0)&(reinf>0))
    _,newB=m.effective_strength(am,reinf,z[j],ad,joint)
    ratio=A/newB
    rec['with_aid']=ratio
    rec['after']=ratio
    rec['result']='unreachable'
    if newB<=B+1e-10:return rec
    revised=(j,b,ad,joint,anchor,am,reinf,am.sum(),reinf.sum()+z[j],A,newB)
    if ratio>1:
        rec['result']='war' if ratio<1.3 else 'demand'
        # No commitment that costs the chair its lead even after intervention.
        if strongest(outcome(o,x,g,a,c,revised,cap))!=p:
            rec.update(result='declined',after=A/B)
        return rec
    rec['result']='peace'
    # Check future safety over all borders of C, including its dependants.
    def exposure(allies):
        worst=0.
        for rival,states in g.items():
            if rival in allies:continue
            attack=np.isin(o,list(states))
            defense=np.isin(o,list(set().union(*(g[k] for k in allies))))
            for tile in np.flatnonzero(np.isin(o,list(g[c])) & (m.adj@attack)):
                da=m.bfs(tile,attack);da[~attack]=np.inf
                if not np.isfinite(da[rival]) or x[rival]<=1e-12:continue
                db=m.bfs(tile,defense);db[~defense]=np.inf
                u,v=m.effective_strength(x,x,z[tile],da,db)
                worst=max(worst,m.strength_ratio(u,v))
        return worst
    rec['alone']=exposure({c});rec['covered']=exposure({p,c})
    if rec['alone']<=1 or rec['covered']>1:return rec
    hh,pp=grant(o,h,seat,c,p,{})
    outer,inner=councils(o,hh,x,seat,pp)
    if p!=seat:inner,_=councils(o,hh,x,p,pp)
    assert c not in outer and np.isclose(inner[c],w[c])
    assert np.isclose(sum(outer.values()),sum(w.values()))
    assert np.isclose(outer[p],w[p]+w[c])
    rec.update(protected=True,chair_share=outer[p]/sum(outer.values()),
               inner_share=inner[c]/sum(inner.values()))
    return rec

def test():
    # Three adjacent capitals. Home is strongest; the rival can demand C.
    o=np.zeros(m.n,dtype=int);o[1]=1;o[2]=2
    h=m.Hierarchy({1:0,2:0})
    x=np.zeros(m.n);x[0]=50;x[1]=35;x[2]=6
    z=2*x
    plan=next(c for c in proposals(o,1,x,z,h) if c[0]==2)
    row=mediate(o,h,x,z,0,1,plan,1,0)
    assert row['result']=='no_lead_change'
    x[0]=38
    row=mediate(o,h,x,z,0,1,plan,1,0)
    assert row['protected'] and row['after']<=1
    hh,p=grant(o,h,0,2,0,{})
    assert councils(o,hh,x,0,p)==({0:44,1:35},{0:38,2:6})
    assert h.parent=={1:0,2:0}
    assert strongest({0:38,1:35,2:6})==0
    assert strongest({0:38,1:41})==1
    # Re-run with the same distant force and test non-home protection.
    x[90]=x[0];x[0]=0;z=2*x
    far=mediate(o,h,x,z,0,1,plan,1,0)
    assert not far['protected'] and far['after']>1
    hh,pp=grant(o,h,0,2,1,{})
    assert hh.parent[2]==1 and councils(o,hh,x,0,pp)[0]=={0:38,1:41}
    print(row,far)
test()
if action=='run':
    oldmeet=meetings
    def shadow(o,h,x,z,y,used,P):
        for a,plan,cap in oldmeet(o,h,x,z,y,used,P):
            if h.root(a)==h.root(plan[1]):
                seat=a if h.under(plan[1],a) else h.parent[a]
                row=mediate(o,h,x,z,seat,a,plan,cap,offices[seat][0])
                records.append(dict(year=y,**row))
            yield a,plan,cap
    m.meetings=shadow
    data=m.run(**args)
    pd.DataFrame(records).to_csv('council/mediation.csv',index=False)
    for name,df in zip(['annual','tiles','battles','diplomacy'],data):
        pd.testing.assert_frame_equal(pd.read_csv(out/(name+'.csv')),pd.read_csv(StringIO(df.to_csv(index=False))),check_dtype=False,rtol=1e-8,atol=1e-7)
    results=pd.DataFrame(records)
    assert len(results)==sum(r['internal'] for r in actions)
    print(results.result.value_counts(),results.protected.sum())
    print(results[results.result.isin(['peace','war','declined'])].to_string(index=False))


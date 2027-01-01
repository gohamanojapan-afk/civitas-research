"""From longrun: python council/all_threats.py vote (or threat, security).
Security retains the original before-after safety check. Use 'check' for local tests.
"""
import sys
from pathlib import Path
check=sys.argv[1]=='check'
if check:sys.argv[1]='vote'
assert sys.argv[1] in ('vote','threat','security')
src=Path('council/run.py').read_text().split('save(m.run(**args))')[0]
exec(src.replace("Path('council')/mode","Path('council/all_threats')/mode").replace('out.mkdir(','out.mkdir(parents=True,'))

def assess_all(owner,base,extra,hierarchy,root,subject):
    assert hierarchy.root(root)==root and hierarchy.parent[subject]==root
    virtual=split(hierarchy,root)
    g=roots(owner,virtual)
    own=g==subject
    # Delegated wars can originate in any subtree bordering the subject.
    origins={}
    for state in set(owner):
        a=state;origins[state]={a}
        while a in virtual.parent:
            a=virtual.parent[a];origins[state].add(a)
    worst=None
    reachable=set()
    for j in np.flatnonzero(own & (m.adj @ (~own))):
        attackers=set()
        for k in m.neighbors[j]:
            if not own[k]:attackers.update(origins[owner[k]])
        for a in sorted(attackers):
            route=m.routes(owner,a,owner[j],j,base,virtual)
            if route is None:continue
            ad,bd,_=route
            A,B=m.effective_strength(base,base,extra[j],ad,bd)
            ratio=m.strength_ratio(A,B)
            reachable.add(j)
            if worst is None or ratio>worst['ratio']:
                worst=dict(ratio=ratio,attack_effective=A,defense_effective=B,
                           border_tile=int(j)+1,capital_distance_tiles=float(ad[a]),
                           threat_root=int(g[a])+1,attacker=int(a)+1)
    if worst is None:
        worst=dict(ratio=0.,attack_effective=0.,defense_effective=None,
                   border_tile=None,capital_distance_tiles=None,threat_root=None,attacker=None)
    return dict(**worst,reachable_targets=len(reachable),
                eligible=bool(base[own].sum()>1e-12 and worst['ratio']<=1.))

old_assess=assess_all
m.independence_assessment=assess if mode=='security' else assess_all
if check:
    # One isolated tile facing a third state; the old sovereign has no border.
    o=np.full(m.n,1);o[0]=0;o[-1]=m.n-1
    h=m.Hierarchy({m.n-1:0})
    x=np.zeros(m.n);x[1]=1.;x[-1]=1.
    z=np.zeros(m.n)
    def trial():return assess_all(o,x,z,h,0,m.n-1)
    a=trial()
    assert a['threat_root']==2
    x[-1]=a['attack_effective']
    assert trial()['ratio']==1 and trial()['eligible']
    x[-1]*=.99
    assert not trial()['eligible']
    x[1]=0
    assert trial()['eligible'] and trial()['reachable_targets']==0
    # A sibling is also a threat after separation.
    h=m.Hierarchy({m.n-1:0,1:0})
    x[1]=1.
    assert trial()['attacker']==2 and not trial()['eligible']
    assert h.parent=={m.n-1:0,1:0}
    # A disconnected foreign capital does not prevent a vassal attack.
    o[:]=0;o[-1]=m.n-1;o[-2]=m.n-2;h=m.Hierarchy({m.n-1:0,m.n-2:2})
    o[m.neighbors[2]]=0;o[2]=2;x[2]=1.;x[-2]=100.
    assert trial()["threat_root"]==3 and trial()["attacker"]==m.n-1 and not trial()["eligible"]
    print('boundary and external threat OK')
else:
    data=m.run(**args)
    for key in ['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error']:
        assert np.all(np.abs(data[0][key])<1e-7)
    save(data)
    pd.DataFrame(log).to_csv(out/'votes.csv',index=False)

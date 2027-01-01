from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'annual_politics/civitas_annual_politics.py').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def cut(a,b):
 global s
 i=s.index(a);j=s.index(b,i)
 s=s[:i]+s[j:]
cut('def independence_after_defeat(', 'def routes(')
cut('def faction_submission(', 'def fight(')
i=s.index('def annual_politics(');j=s.index('class SphereStability:',i)
s=s[:i]+'''def independence_assessment(owner,base,extra,hierarchy,root,subject):
    """Test one hypothetical separation. All other branches remain with the old sovereign.
    Use all reachable border targets as in external expansion, not only the nearest.
    Independence requires no possible old-sovereign attack with ratio > 1.
    """
    assert hierarchy.root(root)==root and hierarchy.parent.get(subject)==root
    virtual=Hierarchy(hierarchy.parent)
    del virtual.parent[subject]
    amask=faction_mask(owner,virtual,root)
    bmask=faction_mask(owner,virtual,subject)
    assert not np.any(amask&bmask)
    reached=np.isfinite(bfs(root,amask))&amask
    candidates=np.flatnonzero(adj[reached].any(axis=0)&bmask)
    worst=None;valid=0
    for j in candidates:
        route=routes(owner,root,owner[j],j,base,virtual)
        if route is None:continue
        ad,bd,_=route
        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        Ae,Be=effective_strength(am,bm,extra[j],ad,bd)
        ratio=strength_ratio(Ae,Be);valid+=1
        # Highest hostile ratio; use tile ID for deterministic ties.
        row=dict(ratio=ratio,attack_effective=Ae,defense_effective=Be,border_tile=int(j)+1,capital_distance_tiles=float(ad[root]))
        if worst is None or ratio>worst['ratio']:worst=row
    if worst is None:
        worst=dict(ratio=0.,attack_effective=0.,defense_effective=None,border_tile=None,capital_distance_tiles=None)
    return dict(**worst,reachable_targets=valid,eligible=bool(base[bmask].sum()>1e-12 and worst['ratio']<=1.))

def annual_fragmentation(owner,base,extra,hierarchy,year):
    """Snapshot beginning-of-year sovereigns; if any direct branch is safe, release ALL direct branches.
    Grandchildren stay with their original immediate overlord. No internal reparenting.
    """
    roots=sorted({hierarchy.root(s) for s in owner})
    events=[]
    for root in roots:
        children=sorted(s for s,parent in hierarchy.parent.items() if parent==root)
        checks=[(s,independence_assessment(owner,base,extra,hierarchy,root,s)) for s in children]
        triggers=[(s,r) for s,r in checks if r['eligible']]
        if not triggers:continue
        trigger,trigger_check=min(triggers,key=lambda e:(e[1]['ratio'],e[0]))
        # Each mask is evaluated before the simultaneous partition.
        masks={s:faction_mask(owner,hierarchy,s) for s in children}
        for s in children:del hierarchy.parent[s]
        for s,assessment in checks:
            assert all(hierarchy.root(v)==s for v in set(owner[masks[s]]))
            events.append(dict(year=year,action='independence',phase='annual_prewar',sphere_root=root+1,former_root=root+1,overlord=root+1,target=s+1,trigger_faction=trigger+1,trigger_ratio=trigger_check['ratio'],own_eligible=assessment['eligible'],faction_states=len(set(owner[masks[s]])),faction_tiles=int(masks[s].sum()),**{k:v for k,v in assessment.items() if k!='eligible'}))
        assert hierarchy.root(root)==root
    return events

'''+s[j:]
change('initial_parent=None,independence=True,negotiation=True,independence_threshold=.5,stable_window=50','initial_parent=None,independence=True,stable_window=50')
change('   realign_events,independent_events=annual_politics(owner,P,base,extra,hierarchy,y,submission_ratio,independence_threshold,negotiation)\n   realignment_count=len(realign_events);independent_count=len(independent_events)\n   diplomacy.extend(realign_events+independent_events)','   independent_events=annual_fragmentation(owner,base,extra,hierarchy,y)\n   independent_count=len(independent_events)\n   diplomacy.extend(independent_events)')
(p/'civitas_fragmentation.py').write_text(s)

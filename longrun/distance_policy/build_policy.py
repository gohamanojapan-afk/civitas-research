from pathlib import Path
p=Path(__file__).resolve().parent
src=p.parent/'experiment/civitas_repeat_submission_war.py'
s=src.read_text()
start=s.index('def select_target(');end=s.index('def faction_mask(',start)
s=s[:start]+'''D0=20.; D1=0.; EXPONENT=3.81; SUBMISSION_RATIO=1.30

def distance_weight(d):
    return np.clip((D0-np.asarray(d))/(D0-D1),0.,1.)**EXPONENT

def effective_strength(am,bm,extra,ad,bd):
    return float(am@distance_weight(ad)),float(bm@distance_weight(bd)+extra)

def strength_ratio(A,B):
    return A/B if B>0 else (np.inf if A>0 else 0.)

def select_target(owner,a,base,extra,hierarchy,submission_ratio=SUBMISSION_RATIO,asked=None):
    """Exhaust eligible diplomacy first, then nearest eligible battle.
    Weakness = distance-adjusted combined defending strength.
    Preserve reachable direct-border restriction and existing routes.
    """
    asked=set() if asked is None else asked
    ra=hierarchy.root(a)
    sphere=np.array([hierarchy.root(s)==ra for s in owner])
    reachable=np.isfinite(bfs(a,sphere)) & (owner==a)
    if base[a]<=1e-12:return None
    candidates=np.flatnonzero(adj[reachable].any(axis=0)&~sphere)
    diplomacy=[];war=[]
    for j in candidates:
        b=owner[j]
        route=routes(owner,a,b,j,base,hierarchy)
        if route is None:continue
        ad,bd,anchor=route
        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        A=float(am.sum());B=float(bm.sum()+extra[j])
        assert not np.any((am>0)&(bm>0))
        Ae,Be=effective_strength(am,bm,extra[j],ad,bd)
        if Ae<=Be or Ae<=0:continue
        ratio=strength_ratio(Ae,Be)
        choice=(j,b,ad,bd,anchor,am,bm,A,B,Ae,Be)
        if ratio>=submission_ratio:
            if (a,hierarchy.root(b)) not in asked and (a,b) not in asked:
                diplomacy.append(((Be,ad[a],int(j)),choice))
        else:
            war.append(((ad[a],Be,int(j)),choice))
    pool=diplomacy or war
    return min(pool,key=lambda item:item[0])[1] if pool else None

'''+s[end:]
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
# Same calibrated ratio is used in faction negotiations, without changing the negotiation order.
replace('        if A>0 and A>B and A>=submission_ratio*B:\n            return A,B,int(j)',
'''        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        Ae,Be=effective_strength(am,bm,extra[j],ad,bd)
        if Ae>0 and Ae>Be and strength_ratio(Ae,Be)>=submission_ratio:
            return A,B,int(j),Ae,Be''')
replace('                A,B,j=terms','                A,B,j,Ae,Be=terms')
replace('former_root=root+1,ratio=A/B if B>0 else np.inf,\n                     attack_force=A,defense_force=B,border_tile=j+1,share=share','former_root=root+1,ratio=strength_ratio(Ae,Be),\n                     attack_force=A,defense_force=B,attack_effective=Ae,defense_effective=Be,border_tile=j+1,share=share')
replace('submission_ratio=1.69,initial_parent','submission_ratio=SUBMISSION_RATIO,initial_parent')
replace('choice=select_target(owner,a,base,extra,hierarchy,distance_priority)','choice=select_target(owner,a,base,extra,hierarchy,submission_ratio,asked)')
replace('j,b,ad,bd,anchor,am,bm,A,B=choice','j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=choice')
replace('if A>=submission_ratio*B:','if strength_ratio(Ae,Be)>=submission_ratio:')
replace('diplomacy.append(dict(year=y,action="submission",overlord=a+1,target=b+1,ratio=A/B if B else np.inf))','diplomacy.append(dict(year=y,action="submission",overlord=a+1,target=b+1,target_root=target_root+1,border_tile=j+1,ratio=strength_ratio(Ae,Be),attack_force=A,defense_force=B,attack_effective=Ae,defense_effective=Be,capital_distance_tiles=ad[cap]))')
replace('   assert hierarchy.root(a)!=hierarchy.root(b)','   assert 1<strength_ratio(Ae,Be)<submission_ratio\n   assert hierarchy.root(a)!=hierarchy.root(b)')
replace('attack_force=A,defense_force=B,attack_states=', 'attack_force=A,defense_force=B,attack_effective=Ae,defense_effective=Be,ratio=strength_ratio(Ae,Be),attack_states=')
(p/'civitas_distance_policy.py').write_text(s)

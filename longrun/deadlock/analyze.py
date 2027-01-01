from pathlib import Path
import sys
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'distance_policy'))
import civitas_distance_policy as m
t=pd.read_csv(p.parent/'distance_policy/policy300_50_tiles.csv')
for s in (40,45):
 alt=pd.read_csv(p.parent/f'distance_policy/policy300_{s}_tiles.csv')
 pd.testing.assert_frame_equal(t,alt)
t=t[t.year==300].sort_values('tile').reset_index(drop=True)
P=t.population.to_numpy();owner=t.owner.to_numpy()-1;root=t.root.to_numpy()-1
h=m.Hierarchy({int(r.owner)-1:int(r.overlord)-1 for r in t.itertuples() if r.overlord>0})
assert np.array_equal(root,[h.root(s) for s in owner])
base=.1*P;extra=.2*P
def evaluate(a,j):
 b=owner[j];route=m.routes(owner,a,b,j,base,h)
 if route is None:return dict(route=False,reason='unreachable_capital_or_no_force')
 ad,bd,anchor=route
 am=np.where(np.isfinite(ad),base,0.);bm=np.where(np.isfinite(bd),base,0.)
 A=am.sum();B=bm.sum()+extra[j];Ae,Be=m.effective_strength(am,bm,extra[j],ad,bd)
 ew=m.distance_weight(bd);aw=m.distance_weight(ad)
 # Same target state's own contribution vs rest of sphere.
 ownB=(bm*ew)[owner==b].sum()+extra[j];otherB=Be-ownB
 ownA=(am*aw)[owner==a].sum()
 R=A/B;Re=Ae/Be
 return dict(route=True,capital_distance=ad[a],A=A,B=B,Aeff=Ae,Beff=Be,ratio_raw=R,ratio_eff=Re,
     Aeff_own=ownA,Aeff_vassals=Ae-ownA,Beff_own=ownB,Beff_allies=otherB,ratio_no_defense_allies=Ae/ownB,
     defense_allies_share=otherB/Be,reason='submission' if Re>=1.3 else ('war' if Re>1 else 'ratio_le_1'))
# Every state -> external target adjacent to its own territory; flag actual accessibility.
rows=[]
for a in sorted(set(owner)):
 own=owner==a;sphere=root==h.root(a)
 target=np.flatnonzero(m.adj[own].any(0)&~sphere)
 allowed=set(np.flatnonzero(m.adj[np.isfinite(m.bfs(a,sphere))&own].any(0)&~sphere))
 for j in target:
  d=evaluate(a,j)
  if j not in allowed:d['reason']='not_reachable_direct_border'
  rows.append(dict(attacker=a+1,attack_root=h.root(a)+1,target=j+1,defender=owner[j]+1,defense_root=root[j]+1,eligible_border=j in allowed,**d))
states=pd.DataFrame(rows)
states.to_csv(p/'state_borders.csv',index=False)
# Every ultimate sphere border: root -> target; hypothetical when direct border restriction excludes.
rows=[]
for a in sorted(set(root)):
 sphere=root==a;direct=owner==a
 reachable=np.isfinite(m.bfs(a,sphere))&direct
 allowed=set(np.flatnonzero(m.adj[reachable].any(0)&~sphere))
 for j in np.flatnonzero(m.adj[sphere].any(0)&~sphere):
  ev=evaluate(a,j);rows.append(dict(attacker=a+1,target=j+1,defender=owner[j]+1,defense_root=root[j]+1,
  direct_border=j in allowed,frontier_states=';'.join(str(x+1) for x in sorted(set(owner[np.flatnonzero(m.adj[j]&sphere)]))),**ev))
roots=pd.DataFrame(rows);roots.to_csv(p/'sphere_borders.csv',index=False)
# Per-state diagnostics, using actual selector for an independent check.
state_summary=[]
for a in sorted(set(owner)):
 z=states[states.attacker==a+1];leg=z[z.eligible_border&z.route];choice=m.select_target(owner,a,base,extra,h)
 assert choice is None
 state_summary.append(dict(state=a+1,root=h.root(a)+1,own_tiles=int((owner==a).sum()),subtree_tiles=sum(h.under(s,a) for s in owner),population=P[owner==a].sum(),direct_candidates=len(z),reachable_candidates=len(leg),max_ratio=leg.ratio_eff.max(),max_raw_ratio=leg.ratio_raw.max(),max_no_allies_ratio=leg.ratio_no_defense_allies.max()))
ss=pd.DataFrame(state_summary);ss.to_csv(p/'state_summary.csv',index=False)
# Root and state counts, not edge counts.
print('states',len(ss),'no direct candidates',sum(ss.direct_candidates==0),'no reachable',sum(ss.reachable_candidates==0))
print('state border candidate counts',states.reason.value_counts().to_dict())
leg=states[states.eligible_border&states.route]
print('legal',len(leg),'raw >1',sum(leg.ratio_raw>1),'eff >1',sum(leg.ratio_eff>1),'no def allies >1',sum(leg.ratio_no_defense_allies>1),'raw and no allies',sum((leg.ratio_raw>1)&(leg.ratio_no_defense_allies>1)))
print('max state candidates',leg.sort_values('ratio_eff',ascending=False).head(8).to_string(index=False))
print('sphere',len(roots),'direct',roots.direct_border.sum(),'hypothetically >1',sum(roots.ratio_eff>1),'hypothetically >=1.3',sum(roots.ratio_eff>=1.3))
print('69 direct',ss[ss.state==69].to_string(index=False))
print('69 root pop',P[root==68].sum(),'own pop',P[owner==68].sum(),'sphere borders',roots[roots.attacker==69].to_string(index=False))
print('69 subordinate frontiers',states[states.attack_root==69].sort_values('ratio_eff',ascending=False).head(12).to_string(index=False))

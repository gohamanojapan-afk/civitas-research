from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'distance_policy/civitas_distance_policy.py').read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
replace('Preserve reachable direct-border restriction and existing routes.','Use reachable borders of the attacker and all descendants; existing routes unchanged.')
replace('    reachable=np.isfinite(bfs(a,sphere)) & (owner==a)','    subtree=np.array([hierarchy.under(s,a) for s in owner])\n    reachable=np.isfinite(bfs(a,sphere)) & subtree')
replace('    reachable=np.isfinite(bfs(a,amask)) & (owner==a)','    reachable=np.isfinite(bfs(a,amask)) & amask')
replace('   a=min(eligible,key=lambda s:(base[owner==s].sum(),s));used.add(a);amask=owner==a;targets=np.flatnonzero(adj[amask].any(axis=0)&~amask)\n   if not len(targets):continue','   a=min(eligible,key=lambda s:(base[owner==s].sum(),s));used.add(a);amask=owner==a\n   # select_target owns the subtree-border eligibility check; never short-circuit on direct borders.')
(p/'civitas_subtree_policy.py').write_text(s)

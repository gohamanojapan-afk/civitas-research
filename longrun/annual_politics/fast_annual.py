"""Exact structural acceleration; no change to thresholds, ordering, distances, or force calculations."""
import inspect
import civitas_annual_politics as m
import numpy as np
def membership(owner,hierarchy,subjects):
    matrix=np.zeros((m.n,m.n),dtype=bool)
    for i,state in enumerate(owner):
        while True:
            matrix[state,i]=True
            if state not in hierarchy.parent:break
            state=hierarchy.parent[state]
    return {s:matrix[s] for s in subjects}

def prefiltered_submission(owner,base,extra,hierarchy,a,b,submission_ratio,masks,frontiers):
    # Negotiation caller supplies live descendants of a common root. Two disjoint
    # subtrees become independent virtual spheres after deleting their parent links.
    amask,bmask=masks[a],masks[b]
    if np.any(amask&bmask) or not np.any(frontiers[a]&bmask):return None
    if base[a]<=1e-12:return None
    reachable=np.isfinite(m.bfs(a,amask))&amask
    targets=np.flatnonzero(m.adj[reachable].any(axis=0)&bmask)
    for j in sorted(targets,key=lambda j:(base[j]+extra[j],j)):
        ad=m.bfs(j,amask);ad[~amask]=np.inf
        if not np.isfinite(ad[a]):continue
        bd=m.bfs(j,bmask);bd[~bmask]=np.inf
        A=float(base[np.isfinite(ad)].sum())
        B=float(base[np.isfinite(bd)].sum()+extra[j])
        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        Ae,Be=m.effective_strength(am,bm,extra[j],ad,bd)
        if Ae>0 and Ae>Be and m.strength_ratio(Ae,Be)>=submission_ratio:
            return A,B,int(j),Ae,Be
    return None

def install():
    source=inspect.getsource(m.negotiate_after_defeat)
    needle='        masks={s:faction_mask(owner,hierarchy,s) for s in subjects}'
    assert source.count(needle)==1
    source=source.replace(needle,'        masks=fast_membership(owner,hierarchy,subjects)\n        frontiers={s:adj[masks[s]].any(axis=0) for s in subjects}')
    needle='                terms=faction_submission(owner,base,extra,hierarchy,a,b,submission_ratio)'
    assert source.count(needle)==1
    source=source.replace(needle,'                terms=fast_submission(owner,base,extra,hierarchy,a,b,submission_ratio,masks,frontiers)')
    m.__dict__['fast_membership']=membership
    m.__dict__['fast_submission']=prefiltered_submission
    exec(compile(source,'<structural prefilter>','exec'),m.__dict__)

from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'fragmentation/civitas_fragmentation.py').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
change('class SphereStability:', '''ABSORPTION_YEARS=5
ABSORPTION_RATIO=.01

class SubordinationClock:
    """Continuous time for each *direct* subordinate/overlord link."""
    def __init__(self,hierarchy,year=0):
        self.links={s:(a,year) for s,a in hierarchy.parent.items()}
    def sync(self,hierarchy,year):
        self.links={s:(a,self.links[s][1] if s in self.links and self.links[s][0]==a else year)
                    for s,a in hierarchy.parent.items()}
    def age(self,subject,year):
        return year-self.links[subject][1] if subject in self.links else None

def annual_absorption(owner,P,K,base,extra,hierarchy,clock,year,c):
    """Merge the direct territories of tiny long-standing vassals into their immediate overlord.
    Compare nominal mobile strength of whole descendant branches, denominator includes candidate.
    Children of an absorbed sovereign retain autonomy under its former overlord.
    """
    events=[];delta_K=np.zeros(n)
    clock.sync(hierarchy,year)
    while True:
        candidates=[]
        for b,a in hierarchy.parent.items():
            age=clock.age(b,year)
            if age<ABSORPTION_YEARS:continue
            sb=float(base[faction_mask(owner,hierarchy,b)].sum())
            sa=float(base[faction_mask(owner,hierarchy,a)].sum())
            if sa>0 and sb<ABSORPTION_RATIO*sa:
                candidates.append((sb/sa,a,b,age,sb,sa))
        if not candidates:break
        ratio,a,b,age,sb,sa=min(candidates)
        pp=P.copy();kk=K.copy();bb=base.sum();ee=extra.sum()
        root=hierarchy.root(a)
        old_roots=tuple(hierarchy.root(s) for s in owner)
        children=sorted(s for s,v in hierarchy.parent.items() if v==b)
        c,event=capture(owner,P,K,base,extra,a,b)
        del hierarchy.parent[b]
        for child in children:hierarchy.parent[child]=a
        hierarchy.prune(owner)
        clock.sync(hierarchy,year)
        assert b not in set(owner) and b not in hierarchy.parent
        assert tuple(hierarchy.root(s) for s in owner)==old_roots
        assert hierarchy.root(a)==root
        assert abs(P.sum()-pp.sum())<1e-7 and abs(base.sum()-bb)<1e-7 and abs(extra.sum()-ee)<1e-7
        assert max(abs(event[v]) for v in ('food_error','industry_error','food_K_error'))<1e-9
        assert np.allclose(K-kk,event['capacity_delta'],atol=1e-8,rtol=1e-10)
        delta_K+=event['capacity_delta']
        events.append(dict(year=year,action='absorption',phase='annual_prewar',overlord=a+1,target=b+1,sphere_root=root+1,subordination_years=age,ratio=ratio,faction_force=sb,overlord_subtree_force=sa,acquired_tiles=event['acquired'],promoted_children=len(children),governance_migrants=event['migrants'],food_error=event['food_error'],industry_error=event['industry_error'],food_K_error=event['food_K_error'],population_error=float(P.sum()-pp.sum())))
    return c,events,delta_K

class SphereStability:''')
change('independence=True,stable_window=50):','independence=True,stable_window=50,absorption=True):')
change('stability=SphereStability(owner,hierarchy,stable_window)','stability=SphereStability(owner,hierarchy,stable_window)\n clock=SubordinationClock(hierarchy);absorption_count=0;absorbed_tiles=0')
change('independences=independent_count,realignments=realignment_count,','independences=independent_count,realignments=realignment_count,absorptions=absorption_count,absorbed_tiles=absorbed_tiles,')
change('overlord=hierarchy.parent.get(owner[j],-1)+1,population=P[j]','overlord=hierarchy.parent.get(owner[j],-1)+1,subordination_years=clock.age(owner[j],y),population=P[j]')
change('  independent_count=0;realignment_count=0','  independent_count=0;realignment_count=0;absorption_count=0;absorbed_tiles=0')
change('   diplomacy.extend(independent_events)\n   stability.observe(owner,hierarchy,y)\n  while True:', '''   diplomacy.extend(independent_events)
   stability.observe(owner,hierarchy,y)
   clock.sync(hierarchy,y)
  if absorption and governance:
   c,absorption_events,dk=annual_absorption(owner,P,K,base,extra,hierarchy,clock,y,c)
   expected_dK+=dk
   absorption_count=len(absorption_events);absorbed_tiles=sum(e['acquired_tiles'] for e in absorption_events)
   diplomacy.extend(absorption_events)
   stability.observe(owner,hierarchy,y)
  while True:''')
change('    if hierarchy.submit(target_root,a):\n     stability.observe','    if hierarchy.submit(target_root,a):\n     clock.sync(hierarchy,y)\n     stability.observe')
change('    hierarchy.prune(owner)\n   stability.observe','    hierarchy.prune(owner)\n    clock.sync(hierarchy,y)\n   stability.observe')
(p/'civitas_absorption.py').write_text(s)

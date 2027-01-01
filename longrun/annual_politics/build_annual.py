from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'unified_policy/civitas_unified_policy.py').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
# Reuse original algorithms exactly. Event metadata explicitly distinguishes annual phase.
change('def run(new=True', '''def annual_politics(owner,P,base,extra,hierarchy,year,submission_ratio,independence_threshold,negotiation=True):
    """One pass over the starting sovereigns; all negotiations before all independence checks."""
    roots=sorted({hierarchy.root(s) for s in owner})
    realign=[]; independ=[]
    if negotiation:
        for root in roots:
            realign.extend(negotiate_after_defeat(owner,P,base,extra,hierarchy,root,year,0,submission_ratio))
    for root in roots:
        independ.extend(independence_after_defeat(owner,P,hierarchy,root,year,0,independence_threshold))
    for event in realign+independ:
        event['phase']='annual_prewar'
        event['sphere_root']=event.pop('defeated_state')
        event['battle_order']=None
    return realign,independ

class SphereStability:
    """Track membership by ultimate sovereign per tile, not internal hierarchy or population."""
    def __init__(self,owner,hierarchy,window=50):
        if not 1<=window<=300: raise ValueError('invalid stability window')
        self.window=window
        self.signature=self.snapshot(owner,hierarchy)
        self.last_change=0
    @staticmethod
    def snapshot(owner,hierarchy):
        return tuple(hierarchy.root(s) for s in owner)
    def observe(self,owner,hierarchy,year):
        current=self.snapshot(owner,hierarchy)
        if current!=self.signature:
            self.signature=current
            self.last_change=year
    def stable_years(self,year):
        return year-self.last_change
    def done(self,year):
        return self.stable_years(year)>=self.window

def run(new=True''')
change('independence_threshold=.5):\n food_share','independence_threshold=.5,stable_window=50):\n if not 1<=years<=300:raise ValueError("years must be 1..300")\n food_share')
change('hierarchy=Hierarchy(initial_parent); diplomacy=[]; independent_count=0; realignment_count=0','hierarchy=Hierarchy(initial_parent); diplomacy=[]; independent_count=0; realignment_count=0\n stability=SphereStability(owner,hierarchy,stable_window)')
change('counts=np.bincount(owner,minlength=n);rows.append(dict(year=y,','counts=np.bincount(owner,minlength=n);rows.append(dict(year=y,stable_years=stability.stable_years(y),last_sphere_change_year=stability.last_change,stop_reason=("stable" if stability.done(y) else "year_limit" if y==years else ""),')
change('  independent_count=0;realignment_count=0\n  while True:', '''  independent_count=0;realignment_count=0
  if independence:
   realign_events,independent_events=annual_politics(owner,P,base,extra,hierarchy,y,submission_ratio,independence_threshold,negotiation)
   realignment_count=len(realign_events);independent_count=len(independent_events)
   diplomacy.extend(realign_events+independent_events)
   stability.observe(owner,hierarchy,y)
  while True:''')
change('     diplomacy.append(dict(year=y,action="submission"','     stability.observe(owner,hierarchy,y)\n     diplomacy.append(dict(year=y,action="submission"')
a=s.index('   if independence:\n    loser=b if win==1 else a')
b=s.index('   assert min(P)',a)
s=s[:a]+'''   stability.observe(owner,hierarchy,y)
'''+s[b:]
change('  record(y,wars,aw,dw,dead,g,pe,ke,me,se,iv)\n print(', '  stability.observe(owner,hierarchy,y)\n  record(y,wars,aw,dw,dead,g,pe,ke,me,se,iv)\n  if stability.done(y):break\n print(')
(p/'civitas_annual_politics.py').write_text(s)

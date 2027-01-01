import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'faction_revision'))
import civitas_faction_revision as m
pct=int(sys.argv[1]); start=time.monotonic();orig=m.annual_fragmentation
def progress(owner,base,extra,hierarchy,year):
    if year==1 or year%25==0:print('year',year,'elapsed',round(time.monotonic()-start,2),flush=True)
    return orig(owner,base,extra,hierarchy,year)
m.annual_fragmentation=progress
a,t,b,d=m.run(years=300,initial=(m.P0,m.K0),absorption_ratio=pct/100)
for label,frame in [('annual',a),('tiles',t),('battles',b),('diplomacy',d)]:
    frame.to_csv(Path(__file__).parent/f'pct{pct}_{label}.csv',index=False)
print('finished',pct,'years',int(a.year.iloc[-1]),'states',int(a.states.iloc[-1]),'spheres',int(a.spheres.iloc[-1]),'absorptions',int(a.absorptions.sum()), 'elapsed',round(time.monotonic()-start,2),flush=True)

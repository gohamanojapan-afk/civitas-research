import sys,time
from pathlib import Path
import civitas_absorption as m
mode=sys.argv[1]; start=time.monotonic()
orig=m.annual_fragmentation
def progress(owner,base,extra,hierarchy,year):
    if year==1 or year%10==0: print('year',year,'elapsed',round(time.monotonic()-start,2),flush=True)
    return orig(owner,base,extra,hierarchy,year)
m.annual_fragmentation=progress
annual,tiles,battles,diplomacy=m.run(years=300,initial=(m.P0,m.K0),absorption=mode=='on')
largest=tiles.groupby(['year','root']).size().groupby('year').max()
annual['largest_sphere']=annual.year.map(largest)
for label,frame in [('annual',annual),('tiles',tiles),('battles',battles),('diplomacy',diplomacy)]:
    frame.to_csv(Path('absorption')/f'long_{mode}_{label}.csv',index=False)
print('finished',mode,round(time.monotonic()-start,2),annual.tail(1).to_dict('records'),flush=True)

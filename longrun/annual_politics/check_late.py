from pathlib import Path
import pandas as pd,numpy as np,time
import civitas_annual_politics as m
from fast_annual import install
p=Path(__file__).resolve().parent
t=pd.read_csv(p/'annual300_50_tiles.csv')
original=m.negotiate_after_defeat
for y in [10,100,299]:
 g=t[t.year==y].sort_values('tile')
 owner=g.owner.to_numpy(int)-1;P=g.population.to_numpy();base=.1*P;extra=.2*P
 parents={int(r.owner)-1:int(r.overlord)-1 for r in g.itertuples() if r.overlord>0}
 h1=m.Hierarchy(parents);h2=m.Hierarchy(parents)
 m.negotiate_after_defeat=original;start=time.monotonic()
 a=m.annual_politics(owner,P,base,extra,h1,y+1,1.3,.5);t1=time.monotonic()-start
 install();start=time.monotonic()
 b=m.annual_politics(owner,P,base,extra,h2,y+1,1.3,.5);t2=time.monotonic()-start
 assert h1.parent==h2.parent and a==b
 print('exact late snapshot',y,'realignments',len(a[0]),'independence',len(a[1]),'seconds',t1,t2,flush=True)

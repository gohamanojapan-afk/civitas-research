from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
import civitas_faction_war as m
out=Path(__file__).resolve().parent
for label,opts in [('control',dict(independence=False,negotiation=False)),('independence',dict(independence=True,negotiation=False)),('faction',dict(independence=True,negotiation=True))]:
    a,t,b,d=m.run(years=100,initial=(m.P0,m.K0),**opts)
    if label=='control':
        with ZipFile(out/'civitas_hierarchy_100y.zip') as z:
            for frame,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:
                with z.open(f'experiment/hierarchy_hierarchy_{n}.csv') as f: past=pd.read_csv(f)
                # Historical annual additionally contains derived summary columns.
                cols=[c for c in past if c in frame]
                pd.testing.assert_frame_equal(frame[cols],past[cols],check_dtype=False,rtol=1e-9,atol=1e-8)
        print('Control replay matches archived dataset',flush=True)
    a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
    a['max_depth']=0
    for yr,g in t.groupby('year'):
        h=m.Hierarchy(dict(zip(g.owner[g.overlord>0],g.overlord[g.overlord>0])))
        def depth(s):
            k=0
            while s in h.parent:s=h.parent[s];k+=1
            return k
        a.loc[a.year==yr,'max_depth']=max(depth(s) for s in g.owner.unique())
    for name,frame in [('annual',a),('tiles',t),('battles',b),('diplomacy',d)]:
        frame.to_csv(out/f'faction_{label}_{name}.csv',index=False)
    print(label,'final',a.iloc[-1].to_dict(),'wars',a.wars.sum(),'attacker wins',a.attacker_wins.sum(),'ind',a.independences.sum(),'realign',a.realignments.sum(),'max pop err',a.population_balance_error.abs().max(),flush=True)
    if len(d): print(d.action.value_counts().to_dict(),flush=True)

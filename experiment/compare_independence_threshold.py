from pathlib import Path
import numpy as np
import pandas as pd
import civitas_faction_threshold_war as m
out=Path(__file__).resolve().parent
for label,threshold in [('50',.5),('45',.45),('40',.4)]:
    a,t,b,d=m.run(years=100,initial=(m.P0,m.K0),independence_threshold=threshold)
    if label=='50':
        for frame,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:
            past=pd.read_csv(out/f'faction_faction_{n}.csv')
            cols=[c for c in past if c in frame]
            pd.testing.assert_frame_equal(frame[cols],past[cols],check_dtype=False,rtol=1e-9,atol=1e-8)
        print('50% regression exact',flush=True)
    a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
    for name,frame in [('annual',a),('tiles',t),('battles',b),('diplomacy',d)]:frame.to_csv(out/f'threshold_{label}_{name}.csv',index=False)
    print(label,'population',a.population.iloc[-1],'states',a.states.iloc[-1],'spheres',a.spheres.iloc[-1],'largest',a.largest_sphere.iloc[-1],'wars',a.wars.sum(),'deaths',a.cumulative_deaths.iloc[-1],'independence',a.independences.sum(),'realignment',a.realignments.sum(),'residual',a.population_balance_error.abs().max(),flush=True)
    print(d[d.action=='independence'].to_string(index=False),flush=True)

from pathlib import Path
import pandas as pd
import numpy as np
import civitas_repeat_submission_war as m
out=Path(__file__).resolve().parent
# One-year fixture: two weak neighbors of strong country 45, all other countries
# share an outside sphere. Real battle engine and selection functions unchanged.
P=np.full(m.n,1000.); P[[44,45,55]]=[100,2,3]
outside=0
parent={s:outside for s in range(1,m.n) if s not in [44,45,55]}
a,t,b,d=m.run(years=1,initial=(P,m.K0),initial_parent=parent,independence=False)
sub=d[(d.action=='submission')&(d.overlord==45)]
assert set(sub.target)=={46,56},sub
assert not b.duplicated(['year','attacker']).any()
print('fixture: two submissions same year',sub.target.tolist(),flush=True)
# Disabled change must reproduce previous 45% exactly.
a,t,b,d=m.run(years=100,initial=(m.P0,m.K0),independence_threshold=.45,repeat_submission=False)
for f,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:
    past=pd.read_csv(out/f'threshold_45_{n}.csv'); cols=[c for c in past if c in f]
    pd.testing.assert_frame_equal(f[cols],past[cols],check_dtype=False,rtol=1e-9,atol=1e-8)
print('disabled regression exact',flush=True)
for label,threshold in [('50',.5),('45',.45),('40',.4)]:
    a,t,b,d=m.run(years=100,initial=(m.P0,m.K0),independence_threshold=threshold)
    a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
    for f,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:f.to_csv(out/f'repeat_{label}_{n}.csv',index=False)
    sub=d[d.action=='submission']
    assert not sub.duplicated(['year','overlord','target']).any()
    assert not b.duplicated(['year','attacker']).any()
    chain=sub.groupby(['year','overlord']).size()
    print(label,'pop',a.population.iloc[-1],'states',a.states.iloc[-1],'spheres',a.spheres.iloc[-1],'largest',a.largest_sphere.iloc[-1],'wars',a.wars.sum(),'deaths',a.cumulative_deaths.iloc[-1],'ind',a.independences.sum(),'realign',a.realignments.sum(),'submission',len(sub),'max chain',chain.max(),'last war',b.year.max(),'resid',a.population_balance_error.abs().max(),flush=True)

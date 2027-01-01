from pathlib import Path
import sys
import numpy as np
import pandas as pd
import civitas_repeat_submission_war as m
out=Path(__file__).resolve().parent
label=sys.argv[1]
a,t,b,d=m.run(years=300,initial=(m.P0,m.K0),independence_threshold=int(label)/100)
a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
for f,n in [(a,'annual'),(t,'tiles'),(b,'battles'),(d,'diplomacy')]:
    past=pd.read_csv(out/f'repeat_{label}_{n}.csv')
    first=f[f.year<=100].reset_index(drop=True)
    assert all(first[c].isna().all() for c in first if c not in past)
    pd.testing.assert_frame_equal(first[past.columns],past,check_dtype=False,rtol=1e-9,atol=1e-8)
    f.to_csv(out/f'repeat300_{label}_{n}.csv',index=False)
sub=d[d.action=='submission']
assert not sub.duplicated(['year','overlord','target']).any()
assert not b.duplicated(['year','attacker']).any()
assert (t.groupby('year').size()==91).all()
assert np.all(t.population>=0)
res=a[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max()
cum=a.population.iloc[-1]-a.population.iloc[0]+a.cumulative_deaths.iloc[-1]-a.natural_increase.sum()
assert abs(cum)<1e-6
print(label,'100y exact','cumulative residual',cum,'max residuals',res.to_dict(),flush=True)
print(a[a.year.isin([100,150,200,250,300])][['year','population','states','spheres','largest_sphere','cumulative_deaths']].to_string(index=False))
for end in [100,150,200,250,300]:
    print(end,'wars',a.loc[a.year<=end,'wars'].sum(),'ind',a.loc[a.year<=end,'independences'].sum(),'realign',a.loc[a.year<=end,'realignments'].sum())
print('last war',b.year.max(),'last submission',sub.year.max(),'roots',t[t.year==300].root.value_counts().to_dict())

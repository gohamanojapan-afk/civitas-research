from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
files=sorted(p.glob('events_*.csv'));assert len(files)==8
e=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
assert (e.groupby('condition_id').winner.nunique()==1).all()
train=set(pd.read_csv(p.parent/'calibration/unique_conditions.csv').condition_id)
assert not set(e.condition_id)&train
g=e.drop_duplicates('condition_id').copy()
g['win']=g.winner.eq('attacker')
assert not g.event_id.duplicated().any()
rng=np.random.default_rng(301)
seeds=sorted(e.seed.unique());I=rng.integers(0,len(seeds),size=(10000,len(seeds)))
def wilson(w,n):
 z=1.95996398454;v=w/n;den=1+z*z/n;c=(v+z*z/(2*n))/den;d=z*np.sqrt(v*(1-v)/n+z*z/(4*n*n))/den
 return c-d,c+d
rows=[]
for name,df in [('historical_eligible',g[g.event_type.isin(['actual','avoided'])]),('actual',g[g.event_type=='actual']),('avoided',g[g.event_type=='avoided']),('newly_selected',g[g.event_type=='previously_rejected_newly_selected']),('all_selected',g)]:
 sel=df[df.selected];n=len(sel);win=int(sel.win.sum());l,h=wilson(win,n)
 sw=sel.groupby('seed').win.sum().reindex(seeds,fill_value=0).values;sn=sel.groupby('seed').size().reindex(seeds,fill_value=0).values
 bw=sw[I].sum(1);bn=sn[I].sum(1);boot=bw[bn>0]/bn[bn>0]
 rows.append(dict(group=name,total_conditions=len(df),selected=n,win=win,win_rate=win/n,wilson_low=l,wilson_high=h,cluster_boot_low=np.quantile(boot,.025),cluster_boot_high=np.quantile(boot,.975),capture_rate=win/df.win.sum() if name in ['historical_eligible','actual','avoided'] else np.nan))
s=pd.DataFrame(rows);s.to_csv(p/'summary.csv',index=False);e.to_csv(p/'all_events.csv',index=False);g.to_csv(p/'unique_events.csv',index=False)
rej=pd.concat([pd.read_csv(f) for f in sorted(p.glob('rejected_*.csv'))]);print('rejected',rej.sum(numeric_only=True).to_dict())
a=pd.concat([pd.read_csv(f) for f in sorted(p.glob('annual_*.csv'))]);print('max errors',a[['population_balance_error','capacity_balance_error','migration_balance_error','soldier_balance_error','square_law_relative_error']].abs().max().to_dict())
print('event errors',e[['soldier_balance_error','square_law_error']].abs().max().to_dict(),'unique',len(g),'total',len(e))
print(s.to_string(index=False))

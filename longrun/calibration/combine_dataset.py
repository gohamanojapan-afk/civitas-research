from pathlib import Path
import pandas as pd
import numpy as np
p=Path(__file__).resolve().parent
e=pd.concat([pd.read_csv(p/f'events_{s}.csv') for s in [40,45,50]],ignore_index=True)
u=pd.concat([pd.read_csv(p/f'units_{s}.csv') for s in [40,45,50]],ignore_index=True)
assert e.event_id.is_unique
assert not u.duplicated(['event_id','tile']).any()
assert (e.groupby('condition_id').winner.nunique()==1).all()
assert (e.groupby('condition_id').event_type.nunique()==1).all()
unique=e.drop_duplicates('condition_id').copy()
unique['occurrences']=unique.condition_id.map(e.condition_id.value_counts())
unique['scenario_count']=unique.condition_id.map(e.groupby('condition_id').threshold.nunique())
unique.to_csv(p/'unique_conditions.csv',index=False)
e.to_csv(p/'all_events.csv',index=False)
u.to_csv(p/'all_units.csv',index=False)
u[u.event_id.isin(unique.event_id)].to_csv(p/'unique_units.csv',index=False)
s=pd.concat([e.groupby(['threshold','event_type','winner']).size().rename('count').reset_index(),unique.groupby(['event_type','winner']).size().rename('count').reset_index().assign(threshold='unique')],ignore_index=True)
s.to_csv(p/'summary.csv',index=False)
print(s.to_string(index=False))
print('all',len(e),'unique',len(unique),'duplicates',len(e)-len(unique),'max residual',e[['soldier_balance_error','square_law_error']].abs().max().to_dict())
print('unique attack win',sum(unique.winner=='attacker'),len(unique))
print('duplicate groups',e.groupby('condition_id').size().value_counts().to_dict())

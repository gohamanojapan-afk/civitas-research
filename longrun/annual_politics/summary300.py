from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).resolve().parent
rows=[];snap=[];rootrows=[]
for method,folder,prefix in [('defeat_trigger',p.parent/'unified_policy','unified300'),('annual_trigger',p,'annual300')]:
 for s in [40,45,50]:
  a,t,b,d=[pd.read_csv(folder/f'{prefix}_{s}_{n}.csv') for n in ['annual','tiles','battles','diplomacy']]
  aw=int((b.winner=='attacker').sum());su=d[d.action=='submission'];end=int(a.year.iloc[-1]);last=t[t.year==end]
  # Count transitions into unity at year-end and first subsequent breakup.
  unity=a.spheres.eq(1);entries=a.loc[unity & ~unity.shift(fill_value=False),'year'];exits=a.loc[~unity & unity.shift(fill_value=False),'year']
  rows.append(dict(method=method,threshold=s/100,end_year=end,stop_reason=a.iloc[-1].get('stop_reason','fixed_300'),last_sphere_change_year=a.iloc[-1].get('last_sphere_change_year',np.nan),stable_years=a.iloc[-1].get('stable_years',np.nan),population=a.population.iloc[-1],states=a.states.iloc[-1],spheres=a.spheres.iloc[-1],largest_sphere=a.largest_sphere.iloc[-1],max_territory=a.max_territory.iloc[-1],wars=len(b),attack_wins=aw,defense_wins=len(b)-aw,attack_win_rate=aw/len(b),submissions=len(su),independences=a.independences.sum(),realignments=a.realignments.sum(),deaths=a.cumulative_deaths.iloc[-1],last_war=b.year.max(),last_submission=su.year.max(),first_direct_unity=a.loc[a.states==1,'year'].min(),first_sphere_unity=entries.min(),unity_entries=len(entries),unity_exits=len(exits),population_residual=a.population.iloc[-1]-a.population.iloc[0]+a.cumulative_deaths.iloc[-1]-a.natural_increase.sum()))
  for y in sorted(set([0,1,5,10,20,50,100,150,200,250,300,end])):
   if y<=end:snap.append(dict(method=method,threshold=s/100,**a[a.year==y].iloc[0].to_dict()))
  for root,g in last.groupby('root'):rootrows.append(dict(method=method,threshold=s/100,year=end,root=root,tiles=len(g),states=g.owner.nunique(),population=g.population.sum()))
  print(method,s,'root sizes',last.root.value_counts().to_dict(),'unity entries',entries.tolist(),'exits',exits.tolist())
pd.DataFrame(rows).to_csv(p/'annual300_summary.csv',index=False)
pd.DataFrame(snap).to_csv(p/'annual300_snapshots.csv',index=False)
pd.DataFrame(rootrows).to_csv(p/'annual300_final_spheres.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))

from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).resolve().parent
rows=[];snap=[]
for method,folder,prefix in [('old',p.parent/'experiment','repeat300'),('new',p,'policy300')]:
 for s in [40,45,50]:
  a,t,b,d=[pd.read_csv(folder/f'{prefix}_{s}_{n}.csv') for n in ['annual','tiles','battles','diplomacy']]
  aw=(b.winner=='attacker').sum();su=d[d.action=='submission']
  rows.append(dict(method=method,threshold=s/100,population=a.population.iloc[-1],states=a.states.iloc[-1],spheres=a.spheres.iloc[-1],largest_sphere=a.largest_sphere.iloc[-1],max_territory=a.max_territory.iloc[-1],wars=len(b),attack_wins=aw,defense_wins=len(b)-aw,attack_win_rate=aw/len(b),submissions=len(su),independences=a.independences.sum(),realignments=a.realignments.sum(),deaths=a.cumulative_deaths.iloc[-1],last_war=b.year.max(),last_submission=su.year.max(),first_direct_unity=a.loc[a.states==1,'year'].min(),first_sphere_unity=a.loc[a.spheres==1,'year'].min(),population_residual=a.population.iloc[-1]-a.population.iloc[0]+a.cumulative_deaths.iloc[-1]-a.natural_increase.sum()))
  for y in [100,150,200,250,300]:
   snap.append(dict(method=method,threshold=s/100,**a[a.year==y].iloc[0].to_dict()))
  if method=='new':
   assert (t[t.year>=10].groupby('tile')[['owner','root','overlord']].nunique()==1).all().all()
   print(s,'root sizes',t[t.year==300].root.value_counts().head(8).to_dict(),'end minus year100',a.population.iloc[-1]-a.population.iloc[100])
pd.DataFrame(rows).to_csv(p/'policy300_summary.csv',index=False);pd.DataFrame(snap).to_csv(p/'policy300_snapshots.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))

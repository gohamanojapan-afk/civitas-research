from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
p=Path(__file__).parent
out=Path('/mnt/data')
data={};summary=[];factions=[]
for pct in [1,2,3,5,10]:
 A,T,B,D=[pd.read_csv(p/f'pct{pct}_{name}.csv') for name in ['annual','tiles','battles','diplomacy']]
 data[pct]=(A,T,B,D)
 assert A.year.iloc[-1]<=300 and (T.groupby('year').size()==91).all()
 assert A.year.iloc[-1]==300 or A.stable_years.iloc[-1]>=50
 assert T.population.min()>=0
 assert A.filter(regex='error').abs().max().max()<1e-7
 residual=A.population.iloc[-1]-A.population.iloc[0]+A.deaths.sum()-A.natural_increase.sum()
 assert abs(residual)<1e-7
 sub=D[D.action=='submission']; ab=D[D.action=='absorption']; ind=D[D.action=='independence']
 if len(ab):
  assert (ab.ratio<pct/100).all() and (ab.subordination_years>=5).all()
  assert ab[['food_error','industry_error','food_K_error','population_error']].abs().max().max()<1e-8
 assert (sub.ratio>=1.30).all() and B.ratio.between(1,1.30,inclusive='neither').all()
 assert not pd.concat([B[['year','attacker']].rename(columns={'attacker':'actor'}),sub[['year','overlord']].rename(columns={'overlord':'actor'})]).duplicated().any()
 depths=[]; maxsphere=[]
 for year,t in T.groupby('year'):
  own=t.set_index('tile').owner.to_dict();par=t.groupby('owner').overlord.first().to_dict()
  level={}
  for s in par:
   assert own[s]==s;node=s;seen=set()
   while par[node]:
    assert node not in seen;seen.add(node);node=par[node]
   level[s]=len(seen)
   assert (t.loc[t.owner==s,'root']==node).all()
  depths.append(max(level.values()));maxsphere.append(int(t.root.value_counts().max()))
 A['max_depth']=depths;A['largest_sphere']=maxsphere
 end=A.year.iloc[-1];t=T[T.year==end]
 for root,t0 in t.groupby('root'):
  factions.append(dict(threshold=pct,root=root,tiles=len(t0),states=t0.owner.nunique(),population=t0.population.sum(),direct_tiles=int((t0.owner==root).sum())))
 # identify repeated immediate resubmission after release, same year and same old overlord
 re=ind.merge(sub,left_on=['year','target','former_root'],right_on=['year','target_root','overlord'],how='inner')
 first=A.loc[A.spheres==1,'year']
 summary.append(dict(threshold=pct,end_year=end,stop_reason=A.stop_reason.iloc[-1],first_unification=int(first.min()) if len(first) else None,unified_years=len(first),spheres=A.spheres.iloc[-1],states=A.states.iloc[-1],largest_sphere=A.largest_sphere.iloc[-1],max_territory=A.max_territory.iloc[-1],largest_state=A.largest_state.iloc[-1],state69_tiles=A.state69_tiles.iloc[-1],max_depth=A.max_depth.iloc[-1],population=A.population.iloc[-1],wars=A.wars.sum(),attacker_wins=A.attacker_wins.sum(),defender_wins=A.defender_wins.sum(),submissions=len(sub),independences=len(ind),fragmentations=ind[['year','former_root']].drop_duplicates().shape[0],same_year_same_overlord_resubmissions=len(re),absorptions=len(ab),deaths=A.deaths.sum(),max_balance_error=A.filter(regex='error').abs().max().max(),population_residual=residual))
 A.to_csv(p/f'pct{pct}_derived_annual.csv',index=False)
 if pct==1:
  local=pd.read_csv(p.parent/'faction_revision/local_annual.csv')
  pd.testing.assert_frame_equal(A[A.year<=10][local.columns].drop(columns='stop_reason').reset_index(drop=True),local.drop(columns='stop_reason'),check_exact=False,rtol=1e-10,atol=1e-10)
S=pd.DataFrame(summary);S.to_csv(p/'summary.csv',index=False)
pd.DataFrame(factions).to_csv(p/'final_spheres.csv',index=False)
print(S.to_string(index=False))
print('PASS: 10-year replay, population, resources, hierarchy, action rights, thresholds, stopping rule')
coords=pd.read_csv(p.parent/'inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=coords.local_q.values,coords.local_r.values
xy=np.c_[np.sqrt(3)*(q+r/2),-1.5*r]
angle=np.arange(6)*np.pi/3+np.pi/6
polys=xy[:,None,:]+np.c_[np.cos(angle),np.sin(angle)][None,:,:]
palette={i:hsv_to_rgb(((i*.61803398875)%1,.55+.12*(i%3),.78+.07*(i%4))) for i in range(1,92)}
palette[69]=[.84,.20,.19]
def draw(ax,T,y,key,title):
 tt=T[T.year==y].sort_values('tile');ax.add_collection(PolyCollection(polys,facecolors=[palette[i] for i in tt[key]],edgecolors='white',linewidth=.4));ax.autoscale_view();ax.set_aspect('equal');ax.axis('off');ax.set_title(title,fontsize=10)
 for i,v in enumerate(tt[key]):
  if tt.tile.iloc[i]==v:ax.text(*xy[i],str(v),ha='center',va='center',fontsize=5,color='#111')
fig,axs=plt.subplots(5,4,figsize=(10,13),layout='constrained')
for j,(pct,(A,T,B,D)) in enumerate(data.items()):
 end=int(A.year.iloc[-1]);ys=[10,50,end]
 for i,y in enumerate(ys):draw(axs[j,i],T,y,'root',f'{pct}% | Year {y} | {int(A.loc[A.year==y,"spheres"].iloc[0])} spheres')
 draw(axs[j,3],T,end,'owner',f'{pct}% | Direct | {int(A.states.iloc[-1])} states')
fig.suptitle('Civitas | Absorption thresholds and political fragmentation',fontweight='bold',fontsize=15)
fig.savefig(out/'civitas_faction_sweep_maps.png',dpi=170);plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained')
for ax,key,title in zip(axs.ravel(),['spheres','states','population','absorptions','independences','largest_sphere'],['Ultimate spheres','Autonomous states','World population','Cumulative absorptions','Cumulative independence releases','Largest sphere (tiles)']):
 for pct,(A,T,B,D) in data.items():
  ax.plot(A.year,A[key].cumsum() if key in ['absorptions','independences'] else A[key],label=f'{pct}%',lw=1.6,alpha=.85)
 ax.set_title(title);ax.set_xlabel('Year');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.suptitle('Civitas | Five absorption thresholds (5-year requirement)',fontsize=15,fontweight='bold')
fig.savefig(out/'civitas_faction_sweep_curves.png',dpi=170);plt.close(fig)

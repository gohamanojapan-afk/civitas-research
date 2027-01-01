import numpy as np,pandas as pd,matplotlib
from pathlib import Path
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
out=Path('/mnt/data')
p=pd.read_csv('inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=p.local_q.values,p.local_r.values
xy=np.c_[np.sqrt(3)*(q+r/2),-1.5*r]
a=np.arange(6)*np.pi/3+np.pi/6
hexes=xy[:,None,:]+np.c_[np.cos(a),np.sin(a)][None,:,:]
colors={i:hsv_to_rgb(((i*.61803398875)%1,.50+.20*(i%3)/2,.80+.15*(i%4)/3)) for i in range(1,92)}
colors[69]=[.84,.20,.19]
data={}
summ=[]
for s in ['on','off']:
 A,T,B,D=[pd.read_csv(f'absorption/long_{s}_{label}.csv') for label in ['annual','tiles','battles','diplomacy']]
 data[s]=(A,T,B,D)
 assert (T.groupby('year').size()==91).all()
 assert A.year.iloc[-1]==60 and A.stable_years.iloc[-1]==50
 assert T[T.year>=10].groupby('tile').root.nunique().max()==1
 for year,block in T.groupby('year'):
    own=block.set_index('tile').owner.to_dict()
    parent=block.groupby('owner').overlord.first().to_dict()
    for row in block.itertuples():
        assert own[row.owner]==row.owner
        node=row.owner;seen=set()
        while parent[node]:
            assert node not in seen
            seen.add(node);node=parent[node]
        assert node==row.root
 assert not pd.concat([B[['year','attacker']].rename(columns={'attacker':'actor'}),D[D.action=='submission'][['year','overlord']].rename(columns={'overlord':'actor'})]).duplicated().any()
 assert B.ratio.between(1,1.30,inclusive='neither').all()
 assert (D.loc[D.action=='submission','ratio']>=1.30).all()
 if s=='on':
    L=pd.read_csv('absorption/local_annual.csv')
    pd.testing.assert_frame_equal(A[A.year<=10][L.columns].drop(columns='stop_reason').reset_index(drop=True),L.drop(columns='stop_reason'),check_exact=False,rtol=1e-10,atol=1e-10)
    ab=D[D.action=='absorption']
    assert (ab.ratio<.01).all() and (ab.subordination_years>=5).all()
    assert ab[['food_error','industry_error','food_K_error','population_error']].abs().max().max()<1e-9
 else: assert not (D.action=='absorption').any()
 assert A.filter(regex='error').abs().max().max()<1e-7
 residual=A.population.iloc[-1]-A.population.iloc[0]+A.deaths.sum()-A.natural_increase.sum()
 assert abs(residual)<1e-7
 summ.append(dict(mode=s,unification_year=A[A.spheres==1].year.min(),end_year=A.year.iloc[-1],root=int(T[T.year==60].root.iloc[0]),states=A.states.iloc[-1],spheres=A.spheres.iloc[-1],population=A.population.iloc[-1],wars=A.wars.sum(),attacker_wins=A.attacker_wins.sum(),defender_wins=A.defender_wins.sum(),submissions=(D.action=='submission').sum(),independences=(D.action=='independence').sum(),absorptions=A.absorptions.sum(),cumulative_deaths=A.deaths.sum(),state69_tiles=A.state69_tiles.iloc[-1],population_residual=residual))
pd.DataFrame(summ).to_csv('absorption/long_summary.csv',index=False)
def draw(ax,T,year,col):
    a=T[T.year==year].sort_values('tile')
    ax.add_collection(PolyCollection(hexes,facecolors=[colors[x] for x in a[col]],edgecolors='#ffffff',linewidth=.35))
    ax.autoscale_view();ax.set_aspect('equal');ax.axis('off')
    for i,v in enumerate(a[col]):
        if a.tile.iloc[i]==v:
            ax.text(*xy[i],str(v),ha='center',va='center',fontsize=5 if col=='root' else 4.4,color='#111')
    ax.set_title(f'Year {year}  |  {a[col].nunique()} '+('spheres' if col=='root' else 'states'),fontsize=10)
years=[0,5,10,20,40,60]
fig,axs=plt.subplots(2,6,figsize=(17,6.4),layout='constrained')
for j,y in enumerate(years):
    for i,col in enumerate(['root','owner']):draw(axs[i,j],data['on'][1],y,col)
fig.suptitle('Civitas | Fragmentation + absorption: 91 tiles',fontsize=17,fontweight='bold')
fig.text(.004,.73,'Ultimate spheres',rotation=90,va='center',fontsize=11)
fig.text(.004,.25,'Direct territories',rotation=90,va='center',fontsize=11)
fig.savefig(out/'civitas_absorption_long_maps.png',dpi=170,bbox_inches='tight');plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained')
for ax,col,title in zip(axs.ravel(),['population','states','spheres','state69_tiles','absorptions','cumulative_deaths'],['World population','Autonomous states','Ultimate spheres','Capital 69 direct tiles','Cumulative absorptions','Cumulative casualties']):
    for s,(A,T,B,D) in data.items():
        ax.plot(A.year,A[col].cumsum() if col=='absorptions' else A[col],label='Absorption ON' if s=='on' else 'Absorption OFF',lw=2,ls='-' if s=='on' else '--',color='#b83a36' if s=='on' else '#35669c')
    ax.axvline(10,color='gray',lw=.8,ls=':');ax.set_title(title);ax.set_xlabel('Year');ax.grid(alpha=.18);ax.legend(fontsize=8)
fig.suptitle('Comparison | Unified at year 10; stopped at year 60',fontsize=15,fontweight='bold')
fig.savefig(out/'civitas_absorption_long_curves.png',dpi=170);plt.close(fig)
print(pd.DataFrame(summ).to_string(index=False))
print('PASS: replay, conservation, hierarchy, actions, thresholds, early stop')

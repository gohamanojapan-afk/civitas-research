from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
p=Path(__file__).resolve().parent
x=pd.read_csv(p.parent/'inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=x.local_q.to_numpy(),x.local_r.to_numpy()
centers=np.column_stack([np.sqrt(3)*(q+r/2),-1.5*r])
th=np.arange(6)*np.pi/3+np.pi/6
hexes=centers[:,None,:]+np.column_stack([np.cos(th),np.sin(th)])[None,:,:]*.99
rng=np.random.default_rng(784);colors=hsv_to_rgb(np.column_stack([(np.arange(91)*.61803398875)%1,.55+.2*rng.random(91),.72+.20*rng.random(91)]))
colors[68]=[.79,.16,.21];colors[28]=[.18,.40,.69];colors[77]=[.95,.56,.12]
fig,axs=plt.subplots(1,2,figsize=(10,5.8),layout='constrained')
for ax,f,t in zip(axs,[p.parent/'distance_policy/policy300_50_tiles.csv',p/'subtree300_50_tiles.csv'],['Direct border (previous)','All descendant borders (new)']):
 d=pd.read_csv(f).query('year==300').sort_values('tile')
 ids=d.root.to_numpy(int)
 ax.add_collection(PolyCollection(hexes,facecolors=colors[ids-1],edgecolors='white',linewidths=.8))
 ax.autoscale();ax.set_aspect('equal');ax.axis('off')
 ax.set_title(f'{t}\n{len(set(ids))} spheres | Largest: {pd.Series(ids).value_counts().max()} tiles',fontsize=12)
 for id in sorted(set(ids)):
  if (ids==id).sum()>4 or id in [69,78]:
   idx=id-1; x0,y0=centers[idx]
   ax.text(x0,y0,str(id),color='white',ha='center',va='center',fontweight='bold',fontsize=10,bbox=dict(boxstyle='round,pad=.2',facecolor='#333333',alpha=.8,edgecolor='none'))
fig.suptitle('Civitas | Year 300 — diplomatic spheres',fontsize=17,fontweight='bold')
fig.savefig(p/'subtree300_final_comparison.png',dpi=180,facecolor='white')

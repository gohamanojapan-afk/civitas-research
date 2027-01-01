from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
t=pd.read_csv(p.parent/'distance_policy/policy300_50_tiles.csv').query('year==300').sort_values('tile')
geom=pd.read_csv(p.parent/'inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=geom.local_q.to_numpy(),geom.local_r.to_numpy()
xy=np.column_stack([np.sqrt(3)*(q+r/2),-1.5*r]);th=np.arange(6)*np.pi/3+np.pi/6
hh=xy[:,None,:]+.99*np.column_stack([np.cos(th),np.sin(th)])[None,:,:]
s=pd.read_csv(p/'state_summary.csv');b=pd.read_csv(p/'sphere_borders.csv')
state=s.set_index('state').max_ratio
sphere=b.groupby('attacker').ratio_eff.max()
target=b[b.attacker==69].set_index('target').ratio_eff
fig,axes=plt.subplots(1,3,figsize=(16,5.5),layout='constrained')
cmap=ListedColormap(['#e6e8eb','#d2e4ef','#80b8d2','#f1c15d','#ba654a'])
norm=BoundaryNorm([-1,0,.5,1,1.3,1000],5)
def draw(ax,colors,title):
 ax.add_collection(PolyCollection(hh,facecolors=colors,edgecolor='white',linewidth=.65))
 ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(title,fontsize=12)
v=t.owner.map(state).fillna(-.5).to_numpy();draw(axes[0],cmap(norm(v)),'Actual: best ratio per sovereign')
v=t.root.map(sphere).fillna(-.5).to_numpy();draw(axes[1],cmap(norm(v)),'Diagnostic: sphere-root frontier')
for ax in axes[:2]:
 for i,row in enumerate(t.itertuples()):
  if row.tile==row.owner and (row.owner==row.root or row.tile==69):
   ax.text(*xy[i],str(row.tile),fontsize=6,ha='center',va='center',color='#263746')
colors=[]
for row in t.itertuples():
 colors.append('#a51b2e' if row.tile==69 else '#e68a8f' if row.root==69 else '#f2c45d' if row.tile in target.index else '#e7e9eb')
draw(axes[2],colors,'Sphere 69: blocked frontier')
for i,row in enumerate(t.itertuples()):
 if row.tile==69:axes[2].text(*xy[i],'69',fontsize=10,ha='center',va='center',color='white',fontweight='bold')
 elif row.tile in target.index:axes[2].text(*xy[i],f'{row.tile}\n{target[row.tile]:.1f}x',fontsize=6.5,ha='center',va='center',color='#493709')
 elif row.root==69:axes[2].text(*xy[i],str(row.tile),fontsize=6.5,ha='center',va='center',color='#6b2330')
axes[0].legend(handles=[Patch(facecolor=cmap(i),label=l) for i,l in enumerate(['No candidate','R < 0.5','0.5 <= R < 1','1 <= R < 1.3','R >= 1.3'])],loc='lower center',bbox_to_anchor=(.5,-.19),ncol=2,fontsize=8,frameon=False)
axes[2].legend(handles=[Patch(facecolor=c,label=l) for c,l in [('#a51b2e','Direct capital'),('#e68a8f','Vassal territory'),('#f2c45d','External target (hypothetical ratio)')]],loc='lower center',bbox_to_anchor=(.5,-.19),fontsize=8,frameon=False)
fig.suptitle('Civitas year 300 | decision deadlock',fontsize=16,fontweight='bold')
fig.savefig(p/'deadlock300.png',dpi=170,facecolor='white');plt.close(fig)

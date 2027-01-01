from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
here=Path(__file__).resolve().parent
p=pd.read_csv(here.parent/'inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=p.local_q.to_numpy(),p.local_r.to_numpy()
center=np.column_stack([np.sqrt(3)*(q+r/2),-1.5*r]);th=np.arange(6)*np.pi/3+np.pi/6
hexes=center[:,None,:]+np.column_stack([np.cos(th),np.sin(th)])[None,:,:]*.99
rng=np.random.default_rng(784);palette=hsv_to_rgb(np.column_stack([(np.arange(91)*.61803398875)%1,.55+.2*rng.random(91),.72+.2*rng.random(91)]));palette[68]=[.79,.16,.21]
labels=[40,45,50]
data=[pd.read_csv(here/f'annual300_{s}_tiles.csv') for s in labels]
annual=[pd.read_csv(here/f'annual300_{s}_annual.csv') for s in labels]
def panel(ax,t,y,key):
 d=t[t.year==y].sort_values('tile');ids=d[key].to_numpy(int)
 ax.add_collection(PolyCollection(hexes,facecolors=palette[ids-1],edgecolors='white',linewidths=.65))
 ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(f'Year {y} | {len(set(ids))} groups',fontsize=9)
 for j in np.unique(ids):
  inds=np.flatnonzero(ids==j)
  if len(inds)>5:
   idx=inds[np.argmin(np.linalg.norm(center[inds]-center[inds].mean(axis=0),axis=1))]
   ax.text(*center[idx],str(j),fontsize=8,ha='center',va='center',color='white',fontweight='bold',bbox=dict(boxstyle='round,pad=.15',facecolor='#333333',alpha=.65,edgecolor='none'))
for key,title,file in [('root','Diplomatic spheres (same color = common ultimate overlord)','annual300_spheres.png'),('owner','Direct control (same color = same sovereign)','annual300_territories.png')]:
 fig,axes=plt.subplots(3,6,figsize=(15,8.5),layout='constrained')
 for row,(t,s) in enumerate(zip(data,labels)):
  end=int(t.year.max());ys=[0,5,10,20,50,end]
  for col,y in enumerate(ys):
   if y>end or (y==end and col!=5):axes[row,col].axis('off');continue
   panel(axes[row,col],t,y,key)
   if col==0:axes[row,col].text(-.04,.5,f'{s}%',transform=axes[row,col].transAxes,rotation=90,va='center',ha='right',fontsize=11,fontweight='bold')
 fig.suptitle(title,fontsize=16,fontweight='bold');fig.savefig(here/file,dpi=170,facecolor='white');plt.close(fig)
old=[pd.read_csv(here.parent/'unified_policy'/f'unified300_{s}_annual.csv') for s in labels]
fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
for df in annual+old:
 df['cumulative_wars']=df.wars.cumsum();df['cumulative_independences']=df.independences.cumsum()
for ax,key,title in zip(axes.flat,['population','spheres','states','largest_sphere','cumulative_wars','cumulative_independences'],['World population','Independent spheres','Direct states','Largest sphere (tiles)','Cumulative wars','Cumulative independences']):
 for new,prev,s,c in zip(annual,old,labels,['#ba3039','#3881be','#269879']):
  ax.plot(prev.year,prev[key],color=c,lw=1.1,ls=':',alpha=.55)
  ax.plot(new.year,new[key],color=c,lw=2,label=f'{s}%')
  ax.scatter(new.year.iloc[-1],new[key].iloc[-1],c=c,s=18,zorder=3)
 ax.set(title=title,xlabel='Year');ax.grid(alpha=.2)
axes[0,0].legend(frameon=False,fontsize=8)
fig.suptitle('Annual politics (solid) vs defeat-triggered politics (dotted)',fontweight='bold')
fig.savefig(here/'annual300_curves.png',dpi=170,facecolor='white');plt.close(fig)
fig,axes=plt.subplots(3,6,figsize=(15,8.5),layout='constrained')
for row,(t,s) in enumerate(zip(data,labels)):
 end=int(t.year.max())
 for col,y in enumerate([100,150,200,250,end-1,end]):
  if y>end:axes[row,col].axis('off');continue
  panel(axes[row,col],t,y,'root')
  if col==0:axes[row,col].text(-.04,.5,f'{s}%',transform=axes[row,col].transAxes,rotation=90,va='center',ha='right',fontsize=11,fontweight='bold')
fig.suptitle('Late diplomatic spheres and final successive years',fontsize=16,fontweight='bold')
fig.savefig(here/'annual300_late.png',dpi=170,facecolor='white');plt.close(fig)

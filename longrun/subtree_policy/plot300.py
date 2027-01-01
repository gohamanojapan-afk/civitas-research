from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
from matplotlib.patches import Patch
here=Path(__file__).resolve().parent
p=pd.read_csv(here.parent/'inputs/civitas_91_population_parameters.csv').sort_values('tile_id')
q,r=p.local_q.to_numpy(),p.local_r.to_numpy()
x=np.sqrt(3)*(q+r/2); y=-1.5*r
center=np.column_stack([x,y]);th=np.arange(6)*np.pi/3+np.pi/6
hexagons=center[:,None,:]+np.column_stack([np.cos(th),np.sin(th)])[None,:,:]*.99
rng=np.random.default_rng(784); hues=(np.arange(91)*.61803398875)%1
palette=hsv_to_rgb(np.column_stack([hues,.55+.2*rng.random(91),.72+.20*rng.random(91)]))
palette[68]=[.79,.16,.21]
labels=['50% threshold','45% threshold','40% threshold']
data=[pd.read_csv(here/f'subtree300_{s}_tiles.csv') for s in ['50','45','40']]
annual=[pd.read_csv(here/f'subtree300_{s}_annual.csv') for s in ['50','45','40']]
for key,title,file in [('root','Diplomatic spheres: identical color = common ultimate overlord','subtree300_spheres.png'),('owner','Direct territorial ownership: identical color = same sovereign','subtree300_territories.png')]:
    fig,axes=plt.subplots(3,5,figsize=(15,9.6),layout='constrained')
    fig.suptitle(title,fontsize=16,fontweight='bold')
    for row,(t,lbl) in enumerate(zip(data,labels)):
        for col,year in enumerate([100,150,200,250,300]):
            ax=axes[row,col]; d=t[t.year==year].sort_values('tile'); ids=d[key].to_numpy(dtype=int)
            ax.add_collection(PolyCollection(hexagons,facecolors=palette[ids-1],edgecolors='#ffffff',linewidths=.6))
            ax.autoscale();ax.set_aspect('equal');ax.axis('off')
            if col==0:ax.text(-.04,.5,lbl,transform=ax.transAxes,rotation=90,va='center',ha='right',fontsize=11,fontweight='bold')
            ax.set_title(f'Year {year}  |  {len(set(ids))} groups',fontsize=10)
            for j in np.unique(ids):
                if (ids==j).sum()>4:
                    inds=np.flatnonzero(ids==j); idx=inds[np.argmin(np.linalg.norm(center[inds]-center[inds].mean(axis=0),axis=1))]
                    ax.text(*center[idx],str(j),fontsize=8,ha='center',va='center',color='white',fontweight='bold',bbox=dict(boxstyle='round,pad=.15',facecolor='#333333',alpha=.65,edgecolor='none'))
    fig.savefig(here/file,dpi=170,facecolor='white');plt.close(fig)
old=[pd.read_csv(here.parent/'distance_policy'/f'policy300_{s}_annual.csv') for s in ['50','45','40']]
fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
for df in annual+old:
    df['cumulative_wars']=df.wars.cumsum();df['cumulative_independences']=df.independences.cumsum()
for ax,key,title in zip(axes.flat,['population','spheres','states','largest_sphere','cumulative_wars','cumulative_deaths'],['World population','Independent spheres','Direct states','Largest sphere (tiles)','Cumulative wars','Cumulative deaths']):
    for new,previous,l,c in zip(annual,old,labels,['#777777','#3881be','#ba3039']):
        ax.plot(previous.year,previous[key],color=c,lw=1.2,ls=':',alpha=.7)
        ax.plot(new.year,new[key],color=c,lw=2,label=l)
    ax.set(title=title,xlabel='Year');ax.grid(alpha=.2)
axes[0,0].legend(frameon=False,fontsize=8)
fig.suptitle('New policy (solid) vs previous policy (dotted)',fontweight='bold')
fig.savefig(here/'subtree300_curves.png',dpi=170,facecolor='white');plt.close(fig)
fig,axes=plt.subplots(2,5,figsize=(15,6.4),layout='constrained')
t=data[0]
for row,(key,label) in enumerate([('root','Diplomatic spheres'),('owner','Direct territories')]):
    for col,year in enumerate([0,1,3,5,10]):
        ax=axes[row,col]; d=t[t.year==year].sort_values('tile');ids=d[key].to_numpy(dtype=int)
        ax.add_collection(PolyCollection(hexagons,facecolors=palette[ids-1],edgecolors='white',linewidths=.6))
        ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(f'Year {year} | {len(set(ids))} groups',fontsize=10)
        if col==0:ax.text(-.04,.5,label,transform=ax.transAxes,rotation=90,va='center',ha='right',fontsize=11,fontweight='bold')
        for j in np.unique(ids):
            if (ids==j).sum()>4:
                inds=np.flatnonzero(ids==j);idx=inds[np.argmin(np.linalg.norm(center[inds]-center[inds].mean(axis=0),axis=1))]
                ax.text(*center[idx],str(j),fontsize=8,ha='center',va='center',color='white',fontweight='bold',bbox=dict(boxstyle='round,pad=.15',facecolor='#333333',alpha=.65,edgecolor='none'))
fig.suptitle('Extended frontier: early evolution (50% independence threshold)',fontweight='bold')
fig.savefig(here/'subtree300_early.png',dpi=170,facecolor='white');plt.close(fig)

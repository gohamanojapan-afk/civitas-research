from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
data=p.parent/'calibration'
e=pd.read_csv(data/'unique_conditions.csv');u=pd.read_csv(data/'unique_units.csv')
D=np.arange(92)
def hist(col,dist):
 return u.pivot_table(index='event_id',columns=dist,values=col,aggfunc='sum',fill_value=0).reindex(e.event_id,fill_value=0).reindex(columns=D,fill_value=0).to_numpy()
A=hist('attack_force','attack_distance');B=hist('defense_base','defense_distance');B[:,0]+=e.defense_extra.to_numpy()
assert np.allclose(A.sum(1),e.attack_force) and np.allclose(B.sum(1),e.defense_force)
Y=e.winner.eq('attacker').to_numpy(); actual=e.event_type.eq('actual').to_numpy()
def weight(d1,d0,exponent):return np.clip((d0-D)/(d0-d1),0,1)**exponent
old=weight(1,10,1.138)
ps=np.r_[np.arange(.01,10.001,.01),np.arange(10.1,50.01,.1)]
frames=[]
for d1 in [0,.25,.5,.75,1]:
 for d0 in np.arange(2,20.01,.25):
  w=np.clip((d0-D)/(d0-d1),0,1)[None,:]**ps[:,None]
  mask=(w@A.T)>(w@B.T)
  count=mask.sum(1);wins=mask@Y.astype(int)
  rate=np.divide(wins,count,out=np.full(len(count),np.nan),where=count>0)
  frames.append(pd.DataFrame(dict(d1=d1,d0=d0,p=ps,count=count,wins=wins,win_rate=rate,recall=wins/Y.sum(),old_curve_mse=((w-old)**2).mean(1))))
g=pd.concat(frames,ignore_index=True);g['target_error']=(g.win_rate-.7).abs()
# Within 1 percentage point, maximize captured successes; then minimize target error, then keep curve nearest earlier weights.
eligible=g[g.target_error<=.01].sort_values(['wins','target_error','old_curve_mse','p'],ascending=[False,True,True,True])
best=eligible.iloc[0]
fixed=g[(g.d1==1)&(g.d0==10)].sort_values(['target_error','wins','old_curve_mse'],ascending=[True,False,True]).iloc[0]
g.to_csv(p/'grid.csv.gz',index=False,compression='gzip')
rows=[]
def evaluate(name,d1,d0,exponent):
 w=weight(d1,d0,exponent);aa=A@w;bb=B@w;m=aa>bb
 for label,sub in [('all',np.ones(len(e),bool)),('actual',actual),('avoided',~actual)]:
  sel=m&sub;winc=(sel&Y).sum();n=sel.sum();total=(Y&sub).sum()
  rows.append(dict(model=name,d1=d1,d0=d0,p=exponent,group=label,count=n,wins=winc,win_rate=winc/n if n else np.nan,recall=winc/total if total else np.nan,total=int(sub.sum())))
 return aa,bb,m
evaluate('old',1,10,1.138)
evaluate('p_only',fixed.d1,fixed.d0,fixed.p)
aa,bb,m=evaluate('new',best.d1,best.d0,best.p)
evaluate('simple_alternative',0,4,.5)
s=pd.DataFrame(rows);s.to_csv(p/'comparison.csv',index=False)
e.assign(A_eff=aa,B_eff=bb,selected=m).to_csv(p/'predictions.csv',index=False)
print(s.to_string(index=False))
print('new weights',weight(best.d1,best.d0,best.p)[:11])
print('fixed max',g[(g.d1==1)&(g.d0==10)].win_rate.max())
print('grid count',len(g))
fig,ax=plt.subplots(figsize=(8,4.8),layout='constrained')
d=np.linspace(0,10,501)
for name,d1,d0,exp,c in [('Previous',1,10,1.138,'#888888'),('Calibrated',best.d1,best.d0,best.p,'#286aa4'),('p only',fixed.d1,fixed.d0,fixed.p,'#dc8a3c')]:
 ax.plot(d,np.clip((d0-d)/(d0-d1),0,1)**exp,label=f'{name}: d1={d1:g}, d0={d0:g}, p={exp:g}',lw=2.4,color=c)
ax.set(xlabel='Distance to battlefield (tiles)',ylabel='Weight',xticks=np.arange(11),ylim=(-.02,1.04));ax.legend();ax.grid(alpha=.2);fig.savefig(p/'distance_curve.png',dpi=170);plt.close(fig)

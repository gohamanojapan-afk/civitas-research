from pathlib import Path
import numpy as np,pandas as pd
from sklearn.isotonic import IsotonicRegression
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
t=pd.read_csv(p.parent/'calibration_stage2/predictions.csv')
v=pd.read_csv(p.parent/'calibration_stage3/unique_events.csv')
assert len(t)==156 and len(v)==1099 and not set(t.condition_id)&set(v.condition_id)
for d in (t,v):
 d['r']=d.A_eff/d.B_eff;d['raw']=d.attack_force/d.defense_force;d['dw']=d.winner.eq('defender')
def wilson(k,n):
 if not n:return np.nan,np.nan
 z=1.95996398454;v=k/n;den=1+z*z/n;c=(v+z*z/(2*n))/den;h=z*np.sqrt(v*(1-v)/n+z*z/(4*n*n))/den
 return c-h,c+h
def row(d):
 n=len(d);k=int(d.dw.sum());lo,hi=wilson(k,n)
 return dict(n=n,defender_wins=k,defender_rate=k/n if n else np.nan,ci_low=lo,ci_high=hi)
grid=np.round(np.arange(1,5.001,.01),2)
iso=IsotonicRegression(increasing=False,out_of_bounds='clip').fit(t.r,t.dw)
curve=pd.DataFrame({'ratio':grid,'local_fit':iso.predict(grid)})
for name,d in [('teacher',t),('validation',v)]:
 for x in grid:
  o=row(d[d.r>=x])
  for key,val in o.items():curve.loc[curve.ratio==x,f'{name}_tail_{key}']=val
curve.to_csv(p/'curve.csv',index=False)
choices=[]
for target in [.05,.10,.15]:
 tail=curve[(curve.teacher_tail_n>=20)&(curve.teacher_tail_defender_rate<=target)].iloc[0]
 local=curve[curve.local_fit<=target].iloc[0]
 choices += [dict(method='tail',target=target,threshold=tail.ratio,fit_rate=tail.teacher_tail_defender_rate),dict(method='local_isotonic',target=target,threshold=local.ratio,fit_rate=local.local_fit)]
choices=pd.DataFrame(choices);choices.to_csv(p/'thresholds.csv',index=False)
rows=[]
for method,target,r,fit in choices.itertuples(index=False,name=None):
 for sample,d in [('teacher',t),('validation',v)]:
  for scope in ['tail','local_band']:
   sub=d[d.r>=r] if scope=='tail' else d[(d.r>=r)&(d.r<r+.05)]
   for group in ['all','actual','avoided','previously_rejected_newly_selected']:
    ss=sub if group=='all' else sub[sub.event_type==group]
    rows.append(dict(method=method,target=target,threshold=r,sample=sample,scope=scope,group=group,**row(ss)))
for sample,d in [('teacher',t),('validation',v)]:
 for field in ['raw','r']:
  sub=d[d[field]>=1.69]
  for group in ['all','actual','avoided','previously_rejected_newly_selected']:
   ss=sub if group=='all' else sub[sub.event_type==group]
   rows.append(dict(method='old_'+field,target=np.nan,threshold=1.69,sample=sample,scope='tail',group=group,**row(ss)))
s=pd.DataFrame(rows);s.to_csv(p/'evaluation.csv',index=False)
bins=np.round(np.r_[1,np.arange(1.05,1.501,.05),1.69,2,100],2)
binrows=[]
for sample,d in [('teacher',t),('validation',v)]:
 for l,h in zip(bins[:-1],bins[1:]):
  for group in ['all','actual','avoided']:
   a=d[(d.r>=l)&(d.r<h)];a=a if group=='all' else a[a.event_type==group];binrows.append(dict(sample=sample,low=l,high=h,group=group,**row(a)))
b=pd.DataFrame(binrows);b.to_csv(p/'ratio_bins.csv',index=False)
print(choices.to_string(index=False));print(s[(s.group=='all')&(((s.method=='local_isotonic')&(s.scope=='local_band'))|((s.method!='local_isotonic')&(s.scope=='tail')))].to_string(index=False))
fig,ax=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
a=ax[0];a.plot(grid,curve.teacher_tail_defender_rate*100,label='Training');a.plot(grid,curve.validation_tail_defender_rate*100,label='Validation')
a.set(xlim=(1,1.75),ylim=(-1,40),title='All cases at or above threshold',xlabel='Effective A / B',ylabel='Defender win rate (%)')
a=ax[1];a.plot(grid,curve.local_fit*100,label='Training monotone fit')
for sample,c in [('teacher','#888888'),('validation','#2f7ba8')]:
 z=b[(b['sample']==sample)&(b.group=='all')&(b.high<=1.69)&(b.n>0)]
 a.scatter((z.low+z.high)/2,z.defender_rate*100,s=25+z.n*.25,label=sample,color=c)
a.set(xlim=(1,1.7),ylim=(-2,102),title='Near a given ratio',xlabel='Effective A / B',ylabel='Defender win rate (%)')
for a in ax:
 for y in [5,10,15]:a.axhline(y,color='gray',alpha=.25,ls='--')
 a.axvline(1.69,color='gray',ls=':',alpha=.8);a.grid(alpha=.18);a.legend(fontsize=8)
fig.savefig(p/'submission_threshold_curve.png',dpi=170);plt.close(fig)

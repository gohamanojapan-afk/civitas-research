from pathlib import Path
import sys,types,hashlib
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent.parent
p=root/'calibration_stage3'
src=root/'experiment/civitas_repeat_submission_war.py'
s=src.read_text()
# Original standalone model is executed with three observation hooks only.
a='    if hierarchy.submit(target_root,a):'
assert s.count(a)==1
s=s.replace(a,'    pre_parent=hierarchy.parent.copy()\n'+a+'\n     observe(locals(),"avoided")')
a='   loss=da+db;loss[j]+=de;P-=loss;K-=c*loss;expected_dK-=c*loss;base-=da+db;extra[j]-=de'
assert s.count(a)==1
s=s.replace(a,'   observe(locals(),"actual")\n'+a)
a='        if A<=B or A<=0:continue'
assert s.count(a)==1
s=s.replace(a,'        if A<=B or A<=0:\n            observe_rejected(locals())\n            continue')
m=types.ModuleType('validation_model');exec(compile(s,str(src),'exec'),m.__dict__)
seed=int(sys.argv[1]);rng=np.random.default_rng(seed)
# Fresh independent realizations, same geography and population model. Positive scale
# both P and K, preserving their per-tile ratio. No fit or label-dependent sampling.
scale=rng.uniform(.5,1.5,m.n)
initial=(m.P0*scale,m.K0*scale)
train=set(pd.read_csv(root/'calibration/unique_conditions.csv').condition_id)
rows=[];units=[];rejected_counts=dict(considered=0,newly_selected=0)
def scores(am,bm,ad,bd,extra):
 w=lambda d:np.maximum(0,1-d/20)**3.81
 return np.dot(am,w(ad)),np.dot(bm,w(bd))+extra
def record(v,kind,result=None):
 a,b,j,anchor=[v[k] for k in ('a','b','j','anchor')]
 cap=v.get('cap',a);am,bm,ad,bd=[v[k].copy() for k in ('am','bm','ad','bd')]
 extra=float(v['extra'][j]);A,B=scores(am,bm,ad,bd,extra)
 key=hashlib.sha256(np.r_[am,bm,np.where(am>0,ad,-1),np.where(bm>0,bd,-1),extra,j,cap,anchor,1.].astype('<f8').tobytes()).hexdigest()
 assert key not in train
 if result is None:result=m.fight(am.copy(),bm.copy(),extra,j,ad.copy(),bd.copy(),anchor,cap,True)
 win,reason,da,db,de,t,first,pauses,ret,iv,se,unarr,mainleft,defleft,withdraw=result
 assert se<1e-8 and iv<1e-9
 eid=f'{seed}-{len(rows)+1:04d}'
 rows.append(dict(seed=seed,event_id=eid,event_type=kind,year=v.get('y'),condition_id=key,attacker=a+1,defender=b+1,target=j+1,capital=cap+1,anchor=anchor+1,attack_force=am.sum(),defense_force=bm.sum()+extra,A_eff=A,B_eff=B,selected=A>B,winner='attacker' if win==1 else 'defender',reason=reason,end_day=t,attack_deaths=da.sum(),defense_deaths=db.sum()+de,soldier_balance_error=se,square_law_error=iv))
 for i in np.flatnonzero((am>0)|(bm>0)|(np.arange(m.n)==j)):
  units.append(dict(event_id=eid,tile=i+1,attack_force=am[i],defense_base=bm[i],defense_extra=extra if i==j else 0.,attack_distance=ad[i] if am[i]>0 else None,defense_distance=bd[i] if bm[i]>0 else None))
def observe(v,kind):
 result=None if kind=='avoided' else tuple(v[k] for k in ('win','reason','da','db','de','t','first','pauses','ret','iv0','se0','unarr','mainleft','defleft','withdraw'))
 record(v,kind,result)
def observe_rejected(v):
 rejected_counts['considered']+=1
 A,B=scores(v['am'],v['bm'],v['ad'],v['bd'],float(v['extra'][v['j']]))
 if A>B:
  rejected_counts['newly_selected']+=1
  record(v,'previously_rejected_newly_selected')
m.observe=observe;m.observe_rejected=observe_rejected
a,t,b,d=m.run(years=100,initial=initial,independence_threshold=.5)
e=pd.DataFrame(rows)
assert (e.event_type=='actual').sum()==len(b)
assert (e.event_type=='avoided').sum()==(d.action=='submission').sum()
assert (e[e.event_type=='actual'].winner.to_numpy()==b.winner.to_numpy()).all()
a.to_csv(p/f'annual_{seed}.csv',index=False);e.to_csv(p/f'events_{seed}.csv',index=False)
pd.DataFrame(units).to_csv(p/f'units_{seed}.csv',index=False)
pd.DataFrame({'tile':np.arange(m.n)+1,'scale':scale,'P0':initial[0],'K0':initial[1]}).to_csv(p/f'initial_{seed}.csv',index=False)
pd.DataFrame([dict(seed=seed,**rejected_counts)]).to_csv(p/f'rejected_{seed}.csv',index=False)
print(seed, e.groupby(['event_type','selected','winner']).size().to_dict(),rejected_counts,flush=True)

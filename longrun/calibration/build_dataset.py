"""Replay baseline with observational hooks; never modify original source."""
from pathlib import Path
import hashlib, sys, types
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent.parent
src=root/'experiment/civitas_repeat_submission_war.py'
source=src.read_text()
# Add callbacks only in a temporary module, at the pre-submission / pre-loss boundary.
a='    if hierarchy.submit(target_root,a):'
b='    pre_parent=hierarchy.parent.copy()\n'+a+'\n     observe(locals(), "avoided", pre_parent)'
assert source.count(a)==1
source=source.replace(a,b)
a='   loss=da+db;loss[j]+=de;P-=loss;K-=c*loss;expected_dK-=c*loss;base-=da+db;extra[j]-=de'
assert source.count(a)==1
source=source.replace(a,'   observe(locals(), "actual", hierarchy.parent.copy())\n'+a)
m=types.ModuleType('instrumented_baseline')
exec(compile(source,str(src),'exec'),m.__dict__)
label=sys.argv[1]
events=[]; units=[]
def observe(v,kind,parents):
    a,b,j,cap,anchor=[v[k] for k in ('a','b','j','cap','anchor')]
    am,bm,ad,bd=[v[k].copy() for k in ('am','bm','ad','bd')]
    extra=float(v['extra'][j])
    # Same unchanged simulation function, no application of virtual losses.
    if kind=='avoided':
        result=m.fight(am.copy(),bm.copy(),extra,j,ad.copy(),bd.copy(),anchor,cap,v['new'])
    else:
        result=tuple(v[k] for k in ('win','reason','da','db','de','t','first','pauses','ret','iv0','se0','unarr','mainleft','defleft','withdraw'))
    win,reason,da,db,de,t,first,pauses,ret,iv,se,unarr,mainleft,defleft,withdraw=result
    assert se<1e-8 and iv<1e-9
    assert np.allclose([am.sum(),bm.sum()+extra],[v['A'],v['B']])
    # Ignore distance to zero-strength contingents; exact float identity for physical conditions.
    hash_data=np.r_[am,bm,np.where(am>0,ad,-1),np.where(bm>0,bd,-1),extra,j,cap,anchor,float(v['new'])]
    key=hashlib.sha256(hash_data.astype('<f8').tobytes()).hexdigest()
    eid=f'{label}-{len(events)+1:03d}'
    h=m.Hierarchy(parents); owner=v['owner']
    events.append(dict(event_id=eid,threshold=int(label)/100,year=v['y'],event_type=kind,condition_id=key,
        battle_order=v['wars']+1 if kind=='actual' else None,attacker=a+1,defender=b+1,target=j+1,capital=cap+1,anchor=anchor+1,
        attack_root=h.root(a)+1,defense_root=h.root(b)+1,attack_force=am.sum(),defense_force=bm.sum()+extra,ratio=am.sum()/(bm.sum()+extra),
        defense_extra=extra,winner='attacker' if win==1 else 'defender',reason=reason,end_day=t,first_contact=first,
        attack_deaths=da.sum(),defense_deaths=db.sum()+de,soldier_balance_error=se,square_law_error=iv))
    for i in range(m.n):
        units.append(dict(event_id=eid,tile=i+1,owner=owner[i]+1,root=h.root(owner[i])+1,overlord=h.parent.get(owner[i],-1)+1,
            population=v['P'][i],available_base=v['base'][i],available_extra=v['extra'][i],attack_force=am[i],defense_base=bm[i],
            defense_extra=extra if i==j else 0.,attack_distance=ad[i] if np.isfinite(ad[i]) else None,
            defense_distance=bd[i] if np.isfinite(bd[i]) else None,attack_arrival_day=4*ad[i] if am[i]>0 else None,
            defense_arrival_day=4*bd[i] if bm[i]>0 else None,extra_arrival_day=0 if i==j and extra>0 else None))
m.observe=observe
frames=m.run(years=300,initial=(m.P0,m.K0),independence_threshold=int(label)/100)
a,t,bt,d=frames
a['largest_sphere']=t.groupby('year').root.apply(lambda r:r.value_counts().max()).to_numpy()
for f,name in zip(frames,('annual','tiles','battles','diplomacy')):
    past=pd.read_csv(root/f'experiment/repeat300_{label}_{name}.csv')
    pd.testing.assert_frame_equal(f[past.columns],past,check_dtype=False,rtol=1e-9,atol=1e-8)
ev=pd.DataFrame(events); uu=pd.DataFrame(units)
actual=ev[ev.event_type=='actual'].reset_index(drop=True)
for col in ('year','attacker','defender','target','winner','reason','attack_force','defense_force','end_day','attack_deaths','defense_deaths'):
    pd.testing.assert_series_equal(actual[col],bt[col],check_dtype=False,rtol=1e-9,atol=1e-8)
sub=d[d.action=='submission'].reset_index(drop=True)
virtual=ev[ev.event_type=='avoided'].reset_index(drop=True)
for col1,col2 in [('year','year'),('attacker','overlord'),('defender','target'),('ratio','ratio')]:
    pd.testing.assert_series_equal(virtual[col1],sub[col2],check_names=False,check_dtype=False,rtol=1e-9,atol=1e-8)
assert (uu.groupby('event_id').size()==m.n).all()
ev.to_csv(root/f'calibration/events_{label}.csv',index=False);uu.to_csv(root/f'calibration/units_{label}.csv',index=False)
print(label,'baseline match',ev.groupby(['event_type','winner']).size().to_dict(),flush=True)

import numpy as np,pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from collections import deque
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import hsv_to_rgb
out=Path('experiment'); inp=Path('inputs')
p=pd.read_csv(inp/'civitas_91_population_parameters.csv').sort_values('tile_id');xy=p[['local_q','local_r']].values;n=len(p)
delta=xy[:,None]-xy[None,:];dist=np.max(np.abs(np.concatenate([delta,delta.sum(axis=2)[...,None]],axis=2)),axis=2);adj=dist==1;W=adj/adj.sum(axis=1)[:,None];neighbors=[np.flatnonzero(v) for v in adj]
z=pd.read_csv(inp/'civitas_seed_outward_only_results.csv');z=z[(z.model=='outward_only')&(z.time==1000)].sort_values('tile_id')
P0=z.population.to_numpy();K0=z.capacity.to_numpy();c=p.c.to_numpy();k=.025
# Stage 1: immutable resource origins; owner is the fixed capital index.
F_origin=p.F_normalized.to_numpy()
I_origin=.2+.75*(p.I_normalized.to_numpy()-.2)
R_origin=-np.log1p(-I_origin)
transfer_share=.5
food_share=np.zeros(n)
transactions=[]
def allocation(owner):
    assert np.all(owner[owner]==owner)
    assert 0<=transfer_share<=1
    capital=(owner==np.arange(n))
    portion=np.where(capital,0.,transfer_share)
    fp=np.where(capital,0.,food_share)
    F=F_origin*(1-fp)+np.bincount(owner,weights=fp*F_origin,minlength=n)
    R=R_origin*(1-portion)+np.bincount(owner,weights=portion*R_origin,minlength=n)
    I=-np.expm1(-R)
    return F,R,I,1.49*I/(I+.5)

def capture(owner,P,K,base,extra,a,j,migrate=True):
    """Post-battle transaction; no new casualties or annual recruitment."""
    old=owner.copy(); b=old[j]
    assert a!=b and old[a]==a
    F,R,I,c=allocation(old)
    acquired=np.flatnonzero(old==b) if j==b else np.array([j])
    owner[acquired]=a
    # Return previous origin allocation first, then attach the acquired origin
    # to the new fixed capital. Old capital's incoming food is not its own.
    available_K=K[acquired]+100*(F_origin[acquired]-F[acquired])
    # c depends only on the new industrial allocation, independent of food.
    _,_,_,new_c=allocation(owner)
    available_margin=available_K-new_c[acquired]*P[acquired]
    new_share=np.minimum(transfer_share,np.maximum(0.,available_margin/(100*F_origin[acquired])))
    food_share[acquired]=new_share
    Fn,Rn,In,cn=allocation(owner)
    dK=100*(Fn-F)
    K+=dK
    after_food=K[acquired].copy()
    after_margin=after_food-cn[acquired]*P[acquired]
    assert np.all(after_margin[available_margin>=0.]>=-1e-8)
    assert np.all(new_share>=0) and np.all(new_share<=transfer_share)
    k_before_migration=K.copy()
    # Net K can be negative (food deficit); do not clip away that deficit.
    # Move predicted excess from newly acquired direct territories only,
    # without replenishing already depleted mobilization pools.
    q=np.maximum((K-cn*P)/(1-cn),0.)
    surplus=np.maximum(P-q,0.)
    available=max(q[a]-P[a],0.)
    migrants=0.; km=np.zeros(n)
    if migrate:
        for j0 in acquired:
            m=min(surplus[j0],available)
            if m<=0: continue
            ratio=m/P[j0]
            for pool in (base,extra):
                v=pool[j0]*ratio;pool[j0]-=v;pool[a]+=v
            P[j0]-=m;P[a]+=m
            km[j0]-=cn[j0]*m;km[a]+=cn[a]*m
            migrants+=m;available-=m
        K+=km
    assert np.allclose(K[acquired]-cn[acquired]*P[acquired],after_margin,rtol=1e-10,atol=1e-8)
    for ii,tile in enumerate(acquired):
        transactions.append(dict(attacker=a+1,defender=b+1,tile=tile+1,K_before_collection=available_K[ii],margin_before_collection=available_margin[ii],margin_after_collection=after_margin[ii],food_share=new_share[ii],K_after_collection=after_food[ii],K_after_migration=K[tile],world_min_K_after_collection=k_before_migration.min(),world_min_K_after_migration=K.min()))
    return cn,dict(acquired=len(acquired), migrants=migrants,food_error=float(Fn.sum()-F_origin.sum()),industry_error=float(Rn.sum()-R_origin.sum()),food_K_error=float(dK.sum()),capacity_delta=dK+km)

def bfs(start,allowed):
 d=np.full(n,np.inf);d[start]=0;q=deque([start])
 while q:
  v=q.popleft()
  for u in neighbors[v]:
   if allowed[u] and np.isinf(d[u]):d[u]=d[v]+1;q.append(u)
 return d
class Hierarchy:
    """Direct overlords, zero-based fixed capital IDs; no depth limit."""
    def __init__(self, parent=None):
        self.parent = dict(parent or {})
        for state in self.parent:
            self.root(state)

    def root(self, state):
        seen=set()
        while state in self.parent:
            if state in seen: raise ValueError("cyclic hierarchy")
            seen.add(state)
            state=self.parent[state]
        return state

    def under(self, state, ancestor):
        while True:
            if state==ancestor: return True
            if state not in self.parent: return False
            state=self.parent[state]

    def submit(self, subject_root, overlord):
        if self.root(subject_root)!=subject_root or self.root(overlord)==subject_root:
            return False
        self.parent[subject_root]=overlord
        return True

    def prune(self, owner):
        alive=set(owner)
        self.parent={v:w for v,w in self.parent.items() if v in alive and w in alive}

def routes(owner,a,b,j,base,hierarchy):
    ra,rb=hierarchy.root(a),hierarchy.root(b)
    if ra==rb: return None
    asphere=np.array([hierarchy.root(s)==ra for s in owner])
    bsphere=np.array([hierarchy.root(s)==rb for s in owner])
    amask=np.array([hierarchy.under(s,a) for s in owner])
    # All same-sphere tiles may be traversed, but only the attack subtree supplies troops.
    ad=bfs(j,asphere);ad[~amask]=np.inf
    bd=bfs(j,bsphere);bd[~bsphere]=np.inf
    eligible=np.flatnonzero(np.isfinite(ad)&(base>1e-12))
    if not len(eligible) or not np.isfinite(ad[a]) or base[a]<=1e-12: return None
    anchor=min(eligible,key=lambda q:(ad[q],q))
    return ad,bd,anchor

D0=20.; D1=0.; EXPONENT=3.81; SUBMISSION_RATIO=1.30

def distance_weight(d):
    return np.clip((D0-np.asarray(d))/(D0-D1),0.,1.)**EXPONENT

def effective_strength(am,bm,extra,ad,bd):
    return float(am@distance_weight(ad)),float(bm@distance_weight(bd)+extra)

def strength_ratio(A,B):
    return A/B if B>0 else (np.inf if A>0 else 0.)

def select_target(owner,a,base,extra,hierarchy,submission_ratio=SUBMISSION_RATIO):
    """Nearest eligible external target, regardless of action type.
    Tie: distance-adjusted combined defending strength, then tile ID.
    Use reachable borders of the attacker and all descendants; existing routes unchanged.
    """
    ra=hierarchy.root(a)
    sphere=np.array([hierarchy.root(s)==ra for s in owner])
    subtree=np.array([hierarchy.under(s,a) for s in owner])
    reachable=np.isfinite(bfs(a,sphere)) & subtree
    if base[a]<=1e-12:return None
    candidates=np.flatnonzero(adj[reachable].any(axis=0)&~sphere)
    pool=[]
    for j in candidates:
        b=owner[j]
        route=routes(owner,a,b,j,base,hierarchy)
        if route is None:continue
        ad,bd,anchor=route
        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        A=float(am.sum());B=float(bm.sum()+extra[j])
        assert not np.any((am>0)&(bm>0))
        Ae,Be=effective_strength(am,bm,extra[j],ad,bd)
        if Ae<=Be or Ae<=0:continue
        choice=(j,b,ad,bd,anchor,am,bm,A,B,Ae,Be)
        pool.append(((ad[a],Be,int(j)),choice))
    return min(pool,key=lambda item:item[0])[1] if pool else None

def faction_mask(owner,hierarchy,state):
    return np.array([hierarchy.under(s,state) for s in owner])

def fight(am,bm,extra,j,ad,bd,anchor,capital,new):
 a0=am.copy();b0=np.r_[bm,extra];a=np.zeros(n);b=np.zeros(n+1)
 ad=4*ad;bd=np.r_[4*bd,0.];first=ad[anchor]
 main=(np.arange(n)==capital) if new else ((ad==first)&(a0>0))
 defmain=np.zeros(n+1,dtype=bool);defmain[j]=True;defmain[n]=True
 ra=np.zeros(n);rb=np.zeros(n+1);withdraw=np.zeros(n)
 events=sorted(set(ad[a0>0])|set(bd[b0>0]));time=0.;iv=0.;win=None;reason='';pauses=0;saw_retreat=0
 def add(t):
  ma=(ad==t);mb=(bd==t);a[ma]+=a0[ma];b[mb]+=b0[mb];ra[ma]=a0[ma];rb[mb]=b0[mb]
 for day in events:
  if day<=first:add(day)
 time=float(first);startA=a.sum();startB=b.sum()
 while win is None:
  A=a.sum();B=b.sum()
  if b[defmain].sum()<=1e-10:win=1;reason='defense_main_eliminated';break
  if ra[main].sum()>0 and a[main].sum()<=a0[main].sum()*2/3+1e-9:win=-1;reason='attack_main_retreat';break
  if A<=1e-12:
   # No attacker at battlefield; wait for future contingent, if any.
   future=[v for v in events if v>time+1e-10 and np.any((ad==v)&(a0>0))]
   if not new or not future:win=-1;reason='no_attack_force';break
   nextA=min(future)
   for v in events:
    if time+1e-10<v<=nextA:add(v)
   time=nextA;pauses+=1;continue
  if B<=1e-12:win=1;reason='defense_main_eliminated';break
  active=(a>1e-12);floor_ratio=np.max((a0[active]*2/3)/a[active]);floor=min(A,max(0.,A*floor_ratio))
  s=A+B;d=A-B;end=np.log(s/abs(d))/(2*k) if abs(d)>1e-14*s else np.inf
  def strength(t):return (s*np.exp(-k*t)+d*np.exp(k*t))/2,(s*np.exp(-k*t)-d*np.exp(k*t))/2
  Aend=np.sqrt(max(0.,d*s)) if d>0 else 0.;tr=np.inf
  if floor>Aend+1e-10:
   hi=end if np.isfinite(end) else 1.
   if not np.isfinite(end):
    while strength(hi)[0]>floor:hi*=2
   tr=0. if floor>=A-1e-10 else brentq(lambda t:strength(t)[0]-floor,0.,hi,xtol=1e-12)
  nextday=min((v for v in events if v>time+1e-10),default=np.inf);span=nextday-time;step=min(span,end,tr)
  assert np.isfinite(step) and step>=-1e-10
  if end<=step+1e-10:AA=Aend;BB=np.sqrt(max(0.,-d*s))
  else:AA,BB=strength(step)
  AA=max(0.,min(AA,A));BB=max(0.,min(BB,B));iv=max(iv,abs((AA*AA-BB*BB)-(A*A-B*B))/max(1.,A*A+B*B))
  a*=AA/A;b*=BB/B;time+=step
  if end<=step+1e-10 and BB<=1e-9:win=1;reason='defense_main_eliminated';break
  if tr<=step+1e-10:
   hit=(a>1e-12)&(a<=a0*2/3+1e-8)
   if (hit&main).any():win=-1;reason='attack_main_retreat';break
   assert hit.any();withdraw[hit]+=a[hit];a[hit]=0.;saw_retreat+=hit.sum()
   if abs(time-nextday)<1e-9:add(nextday)
  elif span<=step+1e-10:add(nextday)
  else:raise RuntimeError('unhandled event')
 da=ra-a-withdraw;db=rb-b
 assert min(da)>=-1e-8 and min(db)>=-1e-8
 se=max(abs(da.sum()+a.sum()+withdraw.sum()+(a0-ra).sum()-a0.sum()),abs(db.sum()+b.sum()+(b0-rb).sum()-b0.sum()))
 return win,reason,da,db[:n],db[n],time,first,pauses,saw_retreat,iv,se,(a0-ra).sum(),a[main].sum(),b[defmain].sum(),withdraw.sum()
def independence_assessment(owner,base,extra,hierarchy,root,subject):
    """Test simultaneous separation of all direct branches; others are neutral.
    Use all reachable border targets as in external expansion, not only the nearest.
    Independence requires no possible old-sovereign attack with ratio > 1.
    """
    assert hierarchy.root(root)==root and hierarchy.parent.get(subject)==root
    virtual=Hierarchy(hierarchy.parent)
    for branch in [s for s,a in virtual.parent.items() if a==root]:
        del virtual.parent[branch]
    amask=faction_mask(owner,virtual,root)
    bmask=faction_mask(owner,virtual,subject)
    assert np.array_equal(amask,owner==root) and not np.any(amask&bmask)
    reached=np.isfinite(bfs(root,amask))&amask
    candidates=np.flatnonzero(adj[reached].any(axis=0)&bmask)
    worst=None;valid=0
    for j in candidates:
        route=routes(owner,root,owner[j],j,base,virtual)
        if route is None:continue
        ad,bd,_=route
        am=np.where(np.isfinite(ad),base,0.)
        bm=np.where(np.isfinite(bd),base,0.)
        Ae,Be=effective_strength(am,bm,extra[j],ad,bd)
        ratio=strength_ratio(Ae,Be);valid+=1
        # Highest hostile ratio; use tile ID for deterministic ties.
        row=dict(ratio=ratio,attack_effective=Ae,defense_effective=Be,border_tile=int(j)+1,capital_distance_tiles=float(ad[root]))
        if worst is None or ratio>worst['ratio']:worst=row
    if worst is None:
        worst=dict(ratio=0.,attack_effective=0.,defense_effective=None,border_tile=None,capital_distance_tiles=None)
    return dict(**worst,reachable_targets=valid,eligible=bool(base[bmask].sum()>1e-12 and worst['ratio']<=1.))

def annual_fragmentation(owner,base,extra,hierarchy,year):
    """Snapshot beginning-of-year sovereigns; if any direct branch is safe, release ALL direct branches.
    Grandchildren stay with their original immediate overlord. No internal reparenting.
    """
    roots=sorted({hierarchy.root(s) for s in owner})
    events=[]
    for root in roots:
        children=sorted(s for s,parent in hierarchy.parent.items() if parent==root)
        checks=[(s,independence_assessment(owner,base,extra,hierarchy,root,s)) for s in children]
        triggers=[(s,r) for s,r in checks if r['eligible']]
        if not triggers:continue
        trigger,trigger_check=min(triggers,key=lambda e:(e[1]['ratio'],e[0]))
        # Each mask is evaluated before the simultaneous partition.
        masks={s:faction_mask(owner,hierarchy,s) for s in children}
        for s in children:del hierarchy.parent[s]
        for s,assessment in checks:
            assert all(hierarchy.root(v)==s for v in set(owner[masks[s]]))
            events.append(dict(year=year,action='independence',phase='annual_prewar',sphere_root=root+1,former_root=root+1,overlord=root+1,target=s+1,trigger_faction=trigger+1,trigger_ratio=trigger_check['ratio'],own_eligible=assessment['eligible'],faction_states=len(set(owner[masks[s]])),faction_tiles=int(masks[s].sum()),**{k:v for k,v in assessment.items() if k!='eligible'}))
        assert hierarchy.root(root)==root
    return events

ABSORPTION_YEARS=5
ABSORPTION_RATIO=.01

class SubordinationClock:
    """Continuous time for each *direct* subordinate/overlord link."""
    def __init__(self,hierarchy,year=0):
        self.links={s:(a,year) for s,a in hierarchy.parent.items()}
    def sync(self,hierarchy,year):
        self.links={s:(a,self.links[s][1] if s in self.links and self.links[s][0]==a else year)
                    for s,a in hierarchy.parent.items()}
    def age(self,subject,year):
        return year-self.links[subject][1] if subject in self.links else None

def annual_absorption(owner,P,K,base,extra,hierarchy,clock,year,c,absorption_ratio=ABSORPTION_RATIO):
    """Merge the direct territories of tiny long-standing vassals into their immediate overlord.
    Compare nominal mobile strength of whole descendant branches, denominator includes candidate.
    Children of an absorbed sovereign retain autonomy under its former overlord.
    """
    if not 0<absorption_ratio<=1: raise ValueError("invalid absorption threshold")
    events=[];delta_K=np.zeros(n)
    clock.sync(hierarchy,year)
    while True:
        candidates=[]
        for b,a in hierarchy.parent.items():
            age=clock.age(b,year)
            if age<ABSORPTION_YEARS:continue
            sb=float(base[faction_mask(owner,hierarchy,b)].sum())
            sa=float(base[faction_mask(owner,hierarchy,a)].sum())
            if sa>0 and sb<absorption_ratio*sa:
                candidates.append((sb/sa,a,b,age,sb,sa))
        if not candidates:break
        ratio,a,b,age,sb,sa=min(candidates)
        pp=P.copy();kk=K.copy();bb=base.sum();ee=extra.sum()
        root=hierarchy.root(a)
        old_roots=tuple(hierarchy.root(s) for s in owner)
        children=sorted(s for s,v in hierarchy.parent.items() if v==b)
        c,event=capture(owner,P,K,base,extra,a,b)
        del hierarchy.parent[b]
        for child in children:hierarchy.parent[child]=a
        hierarchy.prune(owner)
        clock.sync(hierarchy,year)
        assert b not in set(owner) and b not in hierarchy.parent
        assert tuple(hierarchy.root(s) for s in owner)==old_roots
        assert hierarchy.root(a)==root
        assert abs(P.sum()-pp.sum())<1e-7 and abs(base.sum()-bb)<1e-7 and abs(extra.sum()-ee)<1e-7
        assert max(abs(event[v]) for v in ('food_error','industry_error','food_K_error'))<1e-9
        assert np.allclose(K-kk,event['capacity_delta'],atol=1e-8,rtol=1e-10)
        delta_K+=event['capacity_delta']
        events.append(dict(year=year,action='absorption',phase='annual_prewar',overlord=a+1,target=b+1,sphere_root=root+1,subordination_years=age,ratio=ratio,faction_force=sb,overlord_subtree_force=sa,acquired_tiles=event['acquired'],promoted_children=len(children),governance_migrants=event['migrants'],food_error=event['food_error'],industry_error=event['industry_error'],food_K_error=event['food_K_error'],population_error=float(P.sum()-pp.sum())))
    return c,events,delta_K

class SphereStability:
    """Track ultimate sovereign, direct owner and parent relations; ignore population."""
    def __init__(self,owner,hierarchy,window=50):
        if not 1<=window<=300: raise ValueError('invalid stability window')
        self.window=window
        self.signature=self.snapshot(owner,hierarchy)
        self.last_change=0
    @staticmethod
    def snapshot(owner,hierarchy):
        return (tuple(hierarchy.root(s) for s in owner),tuple(owner),tuple(sorted(hierarchy.parent.items())))
    def observe(self,owner,hierarchy,year):
        current=self.snapshot(owner,hierarchy)
        if current!=self.signature:
            self.signature=current
            self.last_change=year
    def stable_years(self,year):
        return year-self.last_change
    def done(self,year):
        return self.stable_years(year)>=self.window

def run(new=True,tol=1e-9,governance=True,years=100,initial=None,distance_priority=False,submission_ratio=SUBMISSION_RATIO,initial_parent=None,independence=True,stable_window=50,absorption=True,absorption_ratio=ABSORPTION_RATIO):
 if not 1<=years<=300:raise ValueError("years must be 1..300")
 if not 0<absorption_ratio<=1:raise ValueError("invalid absorption threshold")
 food_share[:]=0.;transactions.clear()
 P=P0.copy();K=K0.copy();owner=np.arange(n);c=p.c.to_numpy().copy();rows=[];tiles=[];battles=[];cum=0.;cumg=0.;skips=0
 if governance:
  _,_,_,c=allocation(owner)
  # From the agreed remapped resource map, not the old I=1 population snapshot.
  P=p.P0.to_numpy().copy();K=p.K0.to_numpy().copy()
  if initial is not None: P,K=(np.array(v,dtype=float,copy=True) for v in initial)
 start_population=P.sum()
 hierarchy=Hierarchy(initial_parent); diplomacy=[]; independent_count=0; realignment_count=0
 stability=SphereStability(owner,hierarchy,stable_window)
 clock=SubordinationClock(hierarchy);absorption_count=0;absorbed_tiles=0
 def record(y,wars,aw,dw,d,g,pe,ke,me,se,iv):
  counts=np.bincount(owner,minlength=n);rows.append(dict(year=y,stable_years=stability.stable_years(y),last_sphere_change_year=stability.last_change,stop_reason=("stable" if stability.done(y) else "year_limit" if y==years else ""),independences=independent_count,realignments=realignment_count,absorptions=absorption_count,absorbed_tiles=absorbed_tiles,population=P.sum(),states=len(set(owner)),spheres=len(set(hierarchy.root(s) for s in owner)),max_territory=counts.max(),largest_state=counts.argmax()+1,state69_tiles=counts[68],wars=wars,attacker_wins=aw,defender_wins=dw,deaths=d,cumulative_deaths=cum,natural_increase=g,population_balance_error=pe,capacity_balance_error=ke,migration_balance_error=me,soldier_balance_error=se,square_law_relative_error=iv))
  for j in range(n):tiles.append(dict(year=y,tile=j+1,owner=owner[j]+1,root=hierarchy.root(owner[j])+1,overlord=hierarchy.parent.get(owner[j],-1)+1,subordination_years=clock.age(owner[j],y),population=P[j],capacity=K[j]))
 record(0,0,0,0,0.,0.,0.,0.,0.,0.,0.)
 for y in range(1,years+1):
  prev=P.copy();prevK=K.copy();base=.1*P;extra=.2*P;used=set();wars=aw=dw=0;dead=se=iv=0.;expected_dK=np.zeros(n)
  independent_count=0;realignment_count=0;absorption_count=0;absorbed_tiles=0
  if independence:
   independent_events=annual_fragmentation(owner,base,extra,hierarchy,y)
   independent_count=len(independent_events)
   diplomacy.extend(independent_events)
   stability.observe(owner,hierarchy,y)
   clock.sync(hierarchy,y)
  if absorption and governance:
   c,absorption_events,dk=annual_absorption(owner,P,K,base,extra,hierarchy,clock,y,c,absorption_ratio)
   expected_dK+=dk
   absorption_count=len(absorption_events);absorbed_tiles=sum(e['acquired_tiles'] for e in absorption_events)
   diplomacy.extend(absorption_events)
   stability.observe(owner,hierarchy,y)
  while True:
   eligible=set(owner)-used
   if not eligible:break
   a=min(eligible,key=lambda s:(base[owner==s].sum(),s));used.add(a);amask=owner==a
   # select_target owns the subtree-border eligibility check; never short-circuit on direct borders.
   cap=a if governance else min(np.flatnonzero(amask),key=lambda q:(-P[q],q))
   choice=select_target(owner,a,base,extra,hierarchy,submission_ratio)
   if choice is None:continue
   j,b,ad,bd,anchor,am,bm,A,B,Ae,Be=choice
   if new and (not np.isfinite(ad[cap]) or am[cap]<=1e-12):skips+=1;continue
   # Existing provisional submission ratio; only an independent root can bind its tree.
   if strength_ratio(Ae,Be)>=submission_ratio:
    target_root=hierarchy.root(b)
    # A submission and a war use the same annual action right.
    if hierarchy.submit(target_root,a):
     clock.sync(hierarchy,y)
     stability.observe(owner,hierarchy,y)
     diplomacy.append(dict(year=y,action="submission",overlord=a+1,target=b+1,target_root=target_root+1,border_tile=j+1,ratio=strength_ratio(Ae,Be),attack_force=A,defense_force=B,attack_effective=Ae,defense_effective=Be,capital_distance_tiles=ad[cap]))
     continue
   assert 1<strength_ratio(Ae,Be)<submission_ratio
   assert hierarchy.root(a)!=hierarchy.root(b)
   assert not np.any((am>0)&(bm>0))
   owner0=owner.copy()
   win,reason,da,db,de,t,first,pauses,ret,iv0,se0,unarr,mainleft,defleft,withdraw=fight(am,bm,extra[j],j,ad,bd,anchor,cap,new)
   loss=da+db;loss[j]+=de;P-=loss;K-=c*loss;expected_dK-=c*loss;base-=da+db;extra[j]-=de
   dead+=loss.sum();wars+=1;aw+=win==1;dw+=win==-1;iv=max(iv,iv0);se=max(se,se0)
   event=dict(acquired=0,migrants=0.)
   if win==1:
    if governance:
     pp=P.sum();bb=base.sum();ee=extra.sum()
     c,event=capture(owner,P,K,base,extra,a,j)
     expected_dK+=event['capacity_delta']
     assert abs(P.sum()-pp)<1e-7 and abs(base.sum()-bb)<1e-7 and abs(extra.sum()-ee)<1e-7
     assert max(abs(event[v]) for v in ('food_error','industry_error','food_K_error'))<1e-9
    else:owner[j]=a
    hierarchy.prune(owner)
    clock.sync(hierarchy,y)
   stability.observe(owner,hierarchy,y)
   assert min(P)>=-1e-8 and min(base)>=-1e-8 and min(extra)>=-1e-8 and min(P-base-extra)>=-1e-8
   battles.append(dict(year=y,order=wars,attacker=a+1,defender=b+1,target=j+1,capital_distance_tiles=ad[cap],capital=cap+1,capital_arrival_day=4*ad[cap],capital_force=am[cap],main_origin=cap+1 if new else anchor+1,attack_force=A,defense_force=B,attack_effective=Ae,defense_effective=Be,ratio=strength_ratio(Ae,Be),attack_states=len(set(owner0[am>0])),defense_states=len(set(owner0[bm>0])|{b}),winner='attacker' if win==1 else 'defender',reason=reason,end_day=t,first_contact=first,pauses=pauses,retreating_reinforcements=ret,attack_deaths=da.sum(),defense_deaths=db.sum()+de,acquired_tiles=event["acquired"],governance_migrants=event["migrants"],attack_withdrawn=withdraw,unarrived_attack=unarr,attack_main_survivors=mainleft,defense_main_survivors=defleft))
  assert wars<=len(used)
  def rhs(t,v):
   x,kk=v[:n],v[n:2*n];G=.001*x*(kk-x);M=.0002*x*np.maximum(kk-x,0);flow=M@W-M;d=G+flow;return np.r_[d,c*d,G.sum(),flow.sum()]
  before_growth=P.copy()
  sol=solve_ivp(rhs,[0,1],np.r_[P,K,0.,0.],rtol=tol,atol=tol*.1,method='LSODA');assert sol.success
  P,K=sol.y[:n,-1],sol.y[n:2*n,-1];g,me=sol.y[-2:,-1];cum+=dead;cumg+=g
  pe=P.sum()-prev.sum()+dead-g;ke=max(abs(K-prevK-expected_dK-c*(P-before_growth)))
  assert abs(pe)<1e-7 and ke<1e-8 and abs(me)<1e-8 and se<1e-8 and iv<1e-9 and min(P)>=0 and (governance or min(K)>=0)
  stability.observe(owner,hierarchy,y)
  record(y,wars,aw,dw,dead,g,pe,ke,me,se,iv)
  if stability.done(y):break
 print('cumulative residual',new,P.sum()-start_population+cum-cumg,'skips',skips,flush=True)
 return pd.DataFrame(rows),pd.DataFrame(tiles),pd.DataFrame(battles),pd.DataFrame(diplomacy)

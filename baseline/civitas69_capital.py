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
out=Path('/mnt/data'); inp=Path('inputs')
p=pd.read_csv(inp/'civitas_91_population_parameters.csv').sort_values('tile_id');xy=p[['local_q','local_r']].values;n=len(p)
delta=xy[:,None]-xy[None,:];dist=np.max(np.abs(np.concatenate([delta,delta.sum(axis=2)[...,None]],axis=2)),axis=2);adj=dist==1;W=adj/adj.sum(axis=1)[:,None];neighbors=[np.flatnonzero(v) for v in adj]
z=pd.read_csv(inp/'civitas_seed_outward_only_results.csv');z=z[(z.model=='outward_only')&(z.time==1000)].sort_values('tile_id')
P0=z.population.to_numpy();K0=z.capacity.to_numpy();c=p.c.to_numpy();k=.025
def bfs(start,allowed):
 d=np.full(n,np.inf);d[start]=0;q=deque([start])
 while q:
  v=q.popleft()
  for u in neighbors[v]:
   if allowed[u] and np.isinf(d[u]):d[u]=d[v]+1;q.append(u)
 return d
def routes(owner,a,b,j,base):
 am=owner==a;bm=owner==b
 ad=bfs(j,am);ad[~am]=np.inf
 eligible=np.flatnonzero(np.isfinite(ad)&(base>1e-12))
 if not len(eligible):return None
 anchor=min(eligible,key=lambda q:(ad[q],q))
 component=np.isfinite(bfs(anchor,am));ad[~component]=np.inf
 bd=bfs(j,bm);bd[~bm]=np.inf
 return ad,bd,anchor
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
def run(new,tol=1e-9):
 P=P0.copy();K=K0.copy();owner=np.arange(n);rows=[];tiles=[];battles=[];cum=0.;cumg=0.;skips=0
 def record(y,wars,aw,dw,d,g,pe,ke,me,se,iv):
  counts=np.bincount(owner,minlength=n);rows.append(dict(year=y,population=P.sum(),states=len(set(owner)),max_territory=counts.max(),largest_state=counts.argmax()+1,state69_tiles=counts[68],wars=wars,attacker_wins=aw,defender_wins=dw,deaths=d,cumulative_deaths=cum,natural_increase=g,population_balance_error=pe,capacity_balance_error=ke,migration_balance_error=me,soldier_balance_error=se,square_law_relative_error=iv))
  for j in range(n):tiles.append(dict(year=y,tile=j+1,owner=owner[j]+1,population=P[j],capacity=K[j]))
 record(0,0,0,0,0.,0.,0.,0.,0.,0.,0.)
 for y in range(1,101):
  prev=P.copy();prevK=K.copy();base=.1*P;extra=.2*P;used=set();wars=aw=dw=0;dead=se=iv=0.
  while True:
   eligible=set(owner)-used
   if not eligible:break
   a=min(eligible,key=lambda s:(base[owner==s].sum(),s));used.add(a);amask=owner==a;targets=np.flatnonzero(adj[amask].any(axis=0)&~amask)
   if not len(targets):continue
   j=min(targets,key=lambda j:(base[j]+extra[j],j));b=owner[j];r=routes(owner,a,b,j,base)
   if r is None:continue
   ad,bd,anchor=r;am=np.where(np.isfinite(ad),base,0.);bm=np.where(np.isfinite(bd),base,0.);A=am.sum();B=bm.sum()+extra[j]
   if A<=B or A<=0:continue
   cap=min(np.flatnonzero(amask),key=lambda q:(-P[q],q))
   if new and (not np.isfinite(ad[cap]) or am[cap]<=1e-12):skips+=1;continue
   win,reason,da,db,de,t,first,pauses,ret,iv0,se0,unarr,mainleft,defleft,withdraw=fight(am,bm,extra[j],j,ad,bd,anchor,cap,new)
   loss=da+db;loss[j]+=de;P-=loss;K-=c*loss;base-=da+db;extra[j]-=de
   dead+=loss.sum();wars+=1;aw+=win==1;dw+=win==-1;iv=max(iv,iv0);se=max(se,se0)
   if win==1:owner[j]=a
   assert min(P)>=-1e-8 and min(base)>=-1e-8 and min(extra)>=-1e-8 and min(P-base-extra)>=-1e-8
   battles.append(dict(year=y,order=wars,attacker=a+1,defender=b+1,target=j+1,capital=cap+1,capital_arrival_day=4*ad[cap],capital_force=am[cap],main_origin=cap+1 if new else anchor+1,attack_force=A,defense_force=B,winner='attacker' if win==1 else 'defender',reason=reason,end_day=t,first_contact=first,pauses=pauses,retreating_reinforcements=ret,attack_deaths=da.sum(),defense_deaths=db.sum()+de,attack_withdrawn=withdraw,unarrived_attack=unarr,attack_main_survivors=mainleft,defense_main_survivors=defleft))
  assert wars<=len(used)
  def rhs(t,v):
   x,kk=v[:n],v[n:2*n];G=.001*x*(kk-x);M=.0002*x*np.maximum(kk-x,0);flow=M@W-M;d=G+flow;return np.r_[d,c*d,G.sum(),flow.sum()]
  sol=solve_ivp(rhs,[0,1],np.r_[P,K,0.,0.],rtol=tol,atol=tol*.1,method='LSODA');assert sol.success
  P,K=sol.y[:n,-1],sol.y[n:2*n,-1];g,me=sol.y[-2:,-1];cum+=dead;cumg+=g
  pe=P.sum()-prev.sum()+dead-g;ke=max(abs(K-prevK-c*(P-prev)))
  assert abs(pe)<1e-7 and ke<1e-8 and abs(me)<1e-8 and se<1e-8 and iv<1e-9 and min(P)>=0 and min(K)>=0
  record(y,wars,aw,dw,dead,g,pe,ke,me,se,iv)
 print('cumulative residual',new,P.sum()-P0.sum()+cum-cumg,'skips',skips,flush=True)
 return pd.DataFrame(rows),pd.DataFrame(tiles),pd.DataFrame(battles)
O,OT,OB=run(False);D,T,B=run(True);E,U,C=run(True,1e-11)
hist=pd.read_csv(inp/'civitas69_connected_retreat_annual.csv');hb=pd.read_csv(inp/'civitas69_connected_retreat_battles.csv');ht=pd.read_csv(inp/'civitas69_connected_retreat_tiles.csv')
cols=['year','attacker','defender','target','winner']
print('old replay',max(abs(O.population-hist.population)),OB[cols].equals(hb[cols]),OT.owner.equals(ht.owner))
print('new tolerance',max(abs(D.population-E.population)),B[cols].equals(C[cols]))
for title,df,bs in [('old',O,OB),('new',D,B)]:
 print(title,df[df.year.isin([0,1,10,20,30,50,75,100])][['year','population','states','max_territory','state69_tiles','cumulative_deaths']].to_string(index=False))
 print('wars',bs.groupby('winner').size().to_dict(),'duration medians',bs.groupby('winner').end_day.median().to_dict(),'duration mean',bs.end_day.mean(),'median',bs.end_day.median(),'max',bs.end_day.max(),'pause battles',sum(bs.pauses>0),'reinforcement retreat battles',sum(bs.retreating_reinforcements>0),'last annexation',bs[bs.winner=='attacker'].year.max())
 print('errors',df.filter(like='error').abs().max().to_dict())
print('old loss with capital unarrived',sum((OB.winner=='defender')&(OB.capital_arrival_day>OB.end_day+1e-9)&np.isfinite(OB.capital_arrival_day)&(OB.capital_force>1e-12)))
root='civitas69_capital'
for obj,suf in [(D,'annual'),(T,'tiles'),(B,'battles')]:obj.to_csv(out/f'{root}_{suf}.csv',index=False)
fig=plt.figure(figsize=(13,9),layout='constrained');gs=fig.add_gridspec(4,6,height_ratios=[1.6,1.6,1.1,1.1])
for idx,(key,title) in enumerate([('population','Total population'),('cumulative_deaths','Cumulative war deaths'),('states','Independent states'),('max_territory','Largest state (tiles)')]):
 ax=fig.add_subplot(gs[idx//2,3*(idx%2):3*(idx%2)+3])
 for data,name,col in [(O,'Prior: first arrival','#647a97'),(D,'New: capital contingent','#16816f')]:ax.plot(data.year,data[key],label=name,color=col,lw=2.2)
 ax.set_title(title,loc='left',fontweight='bold');ax.grid(alpha=.18);ax.set_xlabel('Year');ax.spines[['top','right']].set_visible(False)
 if idx==0:ax.legend(frameon=False)
X=np.sqrt(3)*(xy[:,0]+xy[:,1]/2);Y=-1.5*xy[:,1];ang=np.deg2rad(np.arange(6)*60+30);verts=np.stack([X,Y],axis=1)[:,None,:]+np.stack([np.cos(ang),np.sin(ang)],axis=1)
colors=hsv_to_rgb(np.c_[np.arange(n)*.618034%1,np.full(n,.55),np.full(n,.9)])
for i,(data,name) in enumerate([(OT,'Prior'),(T,'Capital')]):
 for j,y in enumerate([0,5,10,30,50,100]):
  ax=fig.add_subplot(gs[i+2,j]);own=data[data.year==y].owner.to_numpy()-1
  ax.add_collection(PolyCollection(verts,facecolors=colors[own],edgecolors='white',linewidth=.5));ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(f'Year {y} | {len(set(own))} states',fontsize=10)
  if j==0:ax.text(-.05,.5,name,transform=ax.transAxes,rotation=90,ha='right',va='center',fontweight='bold')
fig.suptitle('Civitas | Capital contingent as main army',fontsize=16,fontweight='bold');fig.savefig(out/f'{root}_maps.png',dpi=160,bbox_inches='tight')

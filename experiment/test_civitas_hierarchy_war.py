import numpy as np
import civitas_hierarchy_war as m

def test():
    n=m.n
    assert n==91
    # IDs below are one-based; convert once at boundary.
    parent={45:44,43:45,42:43,41:44,91:43,
            46:47,47:48,49:48,50:49,51:50,1:48}
    h=m.Hierarchy({s-1:t-1 for s,t in parent.items()})
    owner=np.arange(n)
    a,j=44,45
    P=np.full(n,100.)
    P[a]=1000.
    base=.1*P;extra=.2*P
    ad,bd,anchor=m.routes(owner,a,j,j,base,h)
    attack_ids=set(np.flatnonzero(np.isfinite(ad))+1)
    defense_ids=set(np.flatnonzero(np.isfinite(bd))+1)
    assert attack_ids=={42,43,45}
    assert defense_ids=={46,47,48,49,50,51}
    assert not attack_ids&defense_ids
    assert ad[41]==4 and ad[42]==3 and ad[44]==1
    assert 4*bd[50]==20
    assert np.isinf(ad[90]) and np.isinf(bd[0])
    assert m.routes(owner,a,43,43,base,h) is None
    assert not h.submit(43,41)
    assert m.Hierarchy({i:i-1 for i in range(1,n)}).root(n-1)==0
    # Both sides commit their currently available pool exactly once.
    am=np.where(np.isfinite(ad),base,0.)
    bm=np.where(np.isfinite(bd),base,0.)
    win,reason,da,db,de,*tail=m.fight(am,bm,extra[j],j,ad,bd,anchor,a,True)
    loss=da+db;loss[j]+=de
    before=P.sum()
    P-=loss;base-=da+db;extra[j]-=de
    assert np.all(da<=am+1e-9) and np.all(db<=bm+1e-9)
    assert np.min(base)>=-1e-9 and np.min(extra)>=-1e-9
    assert np.min(P-base-extra)>=-1e-9
    pe=abs(before-P.sum()-loss.sum())
    assert pe<1e-9 and tail[5]<1e-9
    # Repeated mobilization is sequential: only surviving pool remains.
    ad2,bd2,_=m.routes(owner,a,j,j,base,h)
    assert np.allclose(np.where(np.isfinite(ad2),base,0.),am-da)
    assert np.allclose(np.where(np.isfinite(bd2),base,0.),bm-db)
    # Capture of a capital removes only relations incident to eliminated states.
    m.food_share[:]=0
    K=m.F_origin*100
    pb=P.sum();bb=base.sum();ee=extra.sum()
    _,ev=m.capture(owner,P,K,base,extra,a,j)
    h.prune(owner)
    assert j not in h.parent and all(v!=j for v in h.parent.values())
    assert max(abs(P.sum()-pb),abs(base.sum()-bb),abs(extra.sum()-ee))<1e-8
    assert max(abs(ev[v]) for v in ('food_error','industry_error','food_K_error'))<1e-9
    print('local: attack',sorted(attack_ids),'defense',sorted(defense_ids),
          'attack arrivals (days)',[(x,4*ad[x-1]) for x in sorted(attack_ids)],
          'defense arrivals (days)',[(x,4*bd[x-1]) for x in sorted(defense_ids)])
    print('local population residual',pe,'soldier residual',tail[5],
          'square law residual',tail[4],'deaths',loss.sum(),'outcome',reason)
    # Smoke: real 91-tile inputs, one year only, actual hierarchy branch.
    rows,tiles,battles,dip=m.run(years=1,initial=(m.P0,m.K0),
                                    initial_parent={s-1:t-1 for s,t in parent.items()})
    assert len(tiles)==182 and len(rows)==2
    print('one year:',rows.iloc[-1].to_dict())
    print('coalition battles',int(((battles.attack_states>1)|(battles.defense_states>1)).sum()) if len(battles) else 0,'submissions',len(dip))
    assert len(battles)>0
    return rows,tiles,battles,dip

if __name__=='__main__':
    test()

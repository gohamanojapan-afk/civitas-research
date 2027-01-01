import numpy as np
import pandas as pd
import civitas_defeat_independence_war as m
import civitas_hierarchy_war as old

def test():
    owner=np.arange(m.n)
    # Root 0, subordinate 1 with child 2, sibling 3.
    parent={1:0,2:1,3:0}
    P=np.zeros(m.n);P[:5]=[50,30,20,0,10000]
    h=m.Hierarchy(parent)
    assert not m.independence_after_defeat(owner,P,h,0,1,1) # exactly 50%
    # Actual casualties change the share from exactly 50% to 50/90.
    P[0]-=10;before=P.copy();original=owner.copy()
    e=m.independence_after_defeat(owner,P,h,0,1,2)
    assert len(e)==1 and e[0]['target']==2 and np.isclose(e[0]['share'],50/90)
    assert h.root(1)==h.root(2)==1 and h.root(3)==0
    assert np.array_equal(P,before) and np.array_equal(owner,original)
    # A losing subordinate with a majority subtree; only its own descendants may break away.
    P[:5]=[10,10,70,10,10000];h=m.Hierarchy(parent)
    e=m.independence_after_defeat(owner,P,h,1,1,1)
    assert len(e)==1 and e[0]['target']==3 and h.root(2)==2 and h.root(1)==0
    # Losing vassal does not cause unrelated sibling to leave.
    P[:5]=[10,10,10,70,10000];h=m.Hierarchy(parent)
    assert not m.independence_after_defeat(owner,P,h,1,1,1)
    # Capital capture: use existing pruning; cannot run independence for extinct state.
    h=m.Hierarchy(parent);captured=owner.copy();captured[0]=4
    h.prune(captured)
    saved=h.parent.copy()
    assert not m.independence_after_defeat(captured,P,h,0,1,1)
    assert h.parent==saved=={2:1}
    # Cascading cut: recompute remaining sphere, independent subtree retained.
    h=m.Hierarchy({1:0,2:0,3:1})
    P[:5]=[10,40,30,20,10000]
    e=m.independence_after_defeat(owner,P,h,0,1,1)
    assert [v['target'] for v in e]==[2,3]
    assert h.root(3)==1
    # Real 91-tile fixture: route all observed event calls through a spy.
    calls=[];original_fn=m.independence_after_defeat
    def spy(owner,P,h,loser,y,o):
        p=P.copy();own=owner.copy()
        ev=original_fn(owner,P,h,loser,y,o)
        assert np.array_equal(p,P) and np.array_equal(own,owner)
        calls.append((y,o,loser+1))
        return ev
    m.independence_after_defeat=spy
    try:
        a,t,b,d=m.run(years=1,initial=(m.P0,m.K0),initial_parent={68:67,66:68})
    finally:m.independence_after_defeat=original_fn
    assert len(calls)==len(b)>0
    assert calls==[(x.year,x.order,x.defender if x.winner=='attacker' else x.attacker) for x in b.itertuples()]
    assert a.population_balance_error.abs().max()<1e-7
    # No battle: strong vassal remains in place despite the majority.
    a0,t0,b0,d0=m.run(years=0,initial=(m.P0,m.K0),initial_parent={68:67})
    assert a0.independences.sum()==0 and t0.loc[t0.tile==69,'overlord'].iloc[0]==68
    # Full peaceful year: everybody shares a root, dominant faction has >50%.
    parent_all={i:0 for i in range(1,m.n)}
    pop=np.full(m.n,1.);pop[68]=1000.
    aa,tt,bb,dd=m.run(years=1,initial=(pop,m.K0),initial_parent=parent_all)
    assert aa.wars.sum()==0 and aa.independences.sum()==0 and tt.loc[(tt.year==1)&(tt.tile==69),'overlord'].iloc[0]==1
    # Switch off change: exact regression against pre-independence engine.
    x=m.run(years=1,initial=(m.P0,m.K0),independence=False)
    y=old.run(years=1,initial=(m.P0,m.K0))
    for xf,yf in zip(x,y):pd.testing.assert_frame_equal(xf[yf.columns],yf)
    print('PASS 50% tie, post-death crossing, subtree, cascades, capital fall, no year-zero trigger, regression')
    print('integrated battles',len(b),'independences',a.independences.sum(),'population residual',a.population_balance_error.abs().max())
if __name__=='__main__':test()

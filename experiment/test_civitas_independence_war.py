import numpy as np
import pandas as pd
import civitas_independence_war as m
import civitas_hierarchy_war as old

def test():
    owner=np.arange(m.n)
    # root 0, subjects 1 and 4, 1's child 2 and grandchild 3.
    parent={1:0,2:1,3:2,4:0}
    h=m.Hierarchy(parent)
    P=np.zeros(m.n);P[:5]=[100,100,20,30,100]
    base=.1*P;extra=.2*P
    before=[x.copy() for x in [owner,P,base,extra]]
    A,D,am,dm=m.independence_strength(owner,base,extra,h,1)
    assert (A,D)==(20,35) and set(np.flatnonzero(dm))=={1,2,3}
    assert set(np.flatnonzero(am))=={0,4}
    events=m.independence_phase(owner,base,extra,h,1)
    assert events[0]['target']==2 and events[0]['defense_states']==3
    assert h.root(1)==1 and h.root(2)==1 and h.root(3)==1
    assert all(np.array_equal(a,b) for a,b in zip(before,[owner,P,base,extra]))
    # refusal and exact tie (single vassal); unrelated enormous state excluded
    for subject_p,expected in [(20,0),(100/3,0),(40,1)]:
        h=m.Hierarchy({1:0});P=np.zeros(m.n);P[:3]=[100,subject_p,1e9]
        e=m.independence_phase(owner,.1*P,.2*P,h,2)
        assert len(e)==expected,(subject_p,e)
    # after first cut, remaining faction can become independent: must recompute.
    h=m.Hierarchy({1:0,2:0});P=np.zeros(m.n);P[:3]=[100,200,40]
    A,D,*_=m.independence_strength(owner,.1*P,.2*P,h,2)
    assert D<A
    e=m.independence_phase(owner,.1*P,.2*P,h,3)
    assert [x['target'] for x in e]==[2,3]
    assert not h.parent
    # 91-tile integrated year from real initial map; seeded dependency on tile 69.
    initial_parent={68:67,66:68}
    a,t,b,d=m.run(years=1,initial=(m.P0,m.K0),initial_parent=initial_parent)
    assert len(t)==182 and a.independences.sum()>=1
    assert (d.action=='independence').sum()==a.independences.sum()
    assert a.population_balance_error.abs().max()<1e-7
    # Regression: disabled phase gives identical output apart from added log fields.
    x=m.run(years=1,initial=(m.P0,m.K0),initial_parent=initial_parent,independence=False)
    y=old.run(years=1,initial=(m.P0,m.K0),initial_parent=initial_parent)
    for xf,yf in zip(x,y):
        pd.testing.assert_frame_equal(xf[yf.columns],yf)
    print('local: pass; example A=20 D=35, independence with two descendants; cascade pass; exact tie refused')
    print('integrated independences',a.independences.sum(),'population residual',a.population_balance_error.abs().max(),'disabled-phase regression PASS')
if __name__=='__main__':test()

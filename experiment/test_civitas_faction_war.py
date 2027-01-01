import numpy as np
import pandas as pd
import civitas_faction_war as m
import civitas_defeat_independence_war as old

def phase(P,parent,loser=40):
    owner=np.arange(m.n);h=m.Hierarchy(parent)
    m.food_share[:]=0
    base=.1*P;extra=.2*P;K=m.K0.copy()
    before=[v.copy() for v in [owner,P,base,extra,K,*m.allocation(owner)]]
    e=m.negotiate_after_defeat(owner,P,base,extra,h,loser,1,1,1.69)
    d=m.independence_after_defeat(owner,P,h,loser,1,1)
    assert all(np.array_equal(a,b) for a,b in zip(before,[owner,P,base,extra,K,*m.allocation(owner)]))
    for s in h.parent:h.root(s)
    return h,e,d

def test():
    owner=np.arange(m.n);P=np.zeros(m.n)
    P[[40,44,45,55]]=[35,40,8,7]
    h,e,d=phase(P,{44:40,45:40,55:40})
    assert [x['target'] for x in e]==[56,46]
    assert e[0]['share']>.5 and e[1]['share']>e[0]['share']
    assert len(d)==1 and h.root(44)==h.root(45)==h.root(55)==44
    print('continued above 50%', [x['share'] for x in e])
    P[40]=100
    h,e,d=phase(P,{44:40,45:40,55:40})
    assert len(e)==2 and not d and h.parent[45]==h.parent[55]==44
    # Same-sphere war and cyclic proposals prohibited; remote and strong target rejected.
    P=np.zeros(m.n);P[[40,44,45,90]]=[100,40,9,1]
    h=m.Hierarchy({44:40,45:40,90:40})
    assert m.faction_submission(owner,.1*P,.2*P,h,44,45,1.69) is None # 4/2.7 < 1.69
    assert m.faction_submission(owner,.1*P,.2*P,h,44,90,1.69) is None # nonadjacent
    assert m.routes(owner,44,45,45,.1*P,h) is None
    h.parent[45]=44
    assert m.faction_submission(owner,.1*P,.2*P,h,45,44,1.69) is None
    # Defense includes target descendants: 0.1 child contingent blocks otherwise-valid demand.
    P[[40,44,45,46]]=[100,40,7,10]
    h=m.Hierarchy({44:40,45:40,46:45})
    assert m.faction_submission(owner,.1*P,.2*P,h,44,45,1.69) is None
    # Exhausted attack pool cannot be restored by negotiations.
    b=.1*P;b[44]=0
    assert m.faction_submission(owner,b,.2*P,h,44,45,1.69) is None
    # One-year real map and exact disabled negotiation regression.
    parent={68:67,66:68}
    a,t,b,d=m.run(years=1,initial=(m.P0,m.K0),initial_parent=parent)
    assert len(t)==182 and a.population_balance_error.abs().max()<1e-7
    x=m.run(years=1,initial=(m.P0,m.K0),initial_parent=parent,negotiation=False)
    y=old.run(years=1,initial=(m.P0,m.K0),initial_parent=parent)
    for xf,yf in zip(x,y):pd.testing.assert_frame_equal(xf[yf.columns],yf)
    print('PASS local and disabled-phase regression; integrated wars',len(b),'realignments',a.realignments.sum(),'independences',a.independences.sum(),'population residual',a.population_balance_error.abs().max())
if __name__=='__main__':test()

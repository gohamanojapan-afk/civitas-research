"""Replay the archived year 83 snapshot from longrun with python council/year84.py."""
import sys
from pathlib import Path
sys.argv=['council/run.py','vote']
exec(Path('council/run.py').read_text().split('save(m.run(**args))')[0])
for f in ['diplomacy','battles']:
    assert not (pd.read_csv(out/(f+'.csv')).year==84).any()
v=pd.read_csv(out/'tiles.csv').query('year==83').sort_values('tile')
o=v.owner.values-1
h=m.Hierarchy({a-1:b-1 for a,b in zip(v.owner,v.overlord) if b})
x=v.population.values*.1
z=x*2
r=45
groups={r:{r},33:{33},76:{76,68}}
assert set(o)=={45,33,76,68,36} and h.parent=={33:r,76:r,68:76}
assert not any(m.proposals(o,a,x,z,h,a==r) for a in set(o))
plans=m.proposals(o,r,x,z,h)
assert len(plans)==10
masks=np.array([np.isin(o,list(g)) for g in groups.values()])
w=masks@x
def risks(o,h,x,z):
    virtual=split(h,r)
    outer=risk(o,h,x,z)
    inner=risk(o,virtual,x*np.isin(roots(o,virtual),list(groups)),z)
    ans=np.array([[max(a[list(g)]) for g in groups.values()] for a in [outer,inner]])
    assert np.allclose(ans.sum(axis=0),danger(o,h,x,z,r,groups))
    return ans
mode='threat'
pre=risks(o,h,x,z)
rows=[]
for c in plans:
    oo,hh,xx,zz,l=forecast(o,h,x,z,r,groups,c)
    post=risks(oo,hh,xx,zz)
    nw=np.array([xx[np.isin(oo,list(g))].sum() for g in groups.values()])
    if c[-2]/c[-1]>=1.30:nw[0]+=xx[o==36].sum()
    relative=(nw/nw.sum())/(w/w.sum())-1
    loss=(masks@l)/w
    base=relative-loss
    delta=pre-post
    for i,a in enumerate(groups):
        rows.append([c[0]+1,a+1,w[i]/w.sum(),c[-2]/c[-1],relative[i],loss[i],*pre[:,i],*post[:,i],base[i],base[i]+delta[0,i],base[i]+delta[1,i],base[i]+delta[:,i].sum()])
df=pd.DataFrame(rows,columns='tile voter share ratio relative_gain loss_rate external internal external_after internal_after vote outside_only inside_only threat'.split())
print(df.query('tile==11').round(5).to_string(index=False))
current_options=council_options
council_options=lambda options,h: options  # Replay archived ballot first.
mode="vote"
assert decide(o,h,x,z,r,84,set()) is None
legacy=log[-1]
council_options=current_options
assert [c[0]+1 for c in council_options(plans,h)]==[27,48,10,11,50]
for mode in ['vote','threat']:
    decide(o,h,x,z,r,84,set())
    print(log[-1])
    if mode=='vote':
        original=pd.read_csv(out/'votes.csv').query('year==84').iloc[0]
        assert original.target==legacy['target']==11
        assert log[-1]["target"]==10 and log[-1]["passed"] and log[-1]["options"]==5
        assert np.allclose([original.yes,original.no],[legacy['yes'],legacy['no']])
    part=df[df.tile==log[-1]['target']]
    assert np.isclose(part.loc[part[mode]>1e-10,'share'].sum(),log[-1]['yes']/w.sum())
    print(part.round(5).to_string(index=False))
# Keep the archived breakdown unchanged.
# Sensitivity: replace only threat inputs with next levy on surviving population.
mode='threat'
orig=danger
def rebuilt(xx,zz):
    fresh=.1*(10*x-(x-xx)-(z-zz))
    return fresh,2*fresh
def danger(o,h,x,z,r,branches):
    return orig(o,h,*rebuilt(x,z),r,branches)
decide(o,h,x,z,r,84,set())
print('re-levy',log[-1])
for plan in plans:
    j=plan[0]
    if j+1 not in [11,27,log[-1]['target']]:continue
    oo,hh,xx,zz,l=forecast(o,h,x,z,r,groups,plan)
    fresh,extra=rebuilt(xx,zz)
    print('tile',j+1,'37 capital',xx[36],'new defense',xx[j],zz[j])
    danger=orig
    baseline=df[df.tile==j+1].vote.values
    post=risks(oo,hh,fresh,extra)
    print('external,internal,utility',post,baseline+(pre-post).sum(axis=0))
    vh=split(hh,r)
    for enemy in [33,76]:
        rt=m.routes(oo,enemy,r,j,xx,vh)
        if rt:print('attacker',enemy+1,m.effective_strength(xx,xx,zz[j],*rt[:2]))

"""From longrun run with vote, threat or security. Keep archived results intact."""
from pathlib import Path
src=Path('council/run.py').read_text().replace("Path('council')/mode","Path('council/merged')/mode").replace("out.mkdir(","out.mkdir(parents=True,")
exec(src.split('save(m.run(**args))')[0])
original=decide
audit=[]
def decide(o,h,x,z,r,y,used,direct=False,population=None):
    global danger
    nlog=len(log)
    ans=original(o,h,x,z,r,y,used,direct,population)
    if len(log)==nlog:return ans
    row=log[-1]
    opts=council_options(m.proposals(o,r,x,z,h,direct),h)
    for c in opts:
        j=c[0]
        war=c[-2]/c[-1]<1.3
        oo,hh,xx,zz,_=forecast(o,h,x,z,r,{},c)
        isolated=war and oo[j]==r and not np.isfinite(m.bfs(r,roots(oo,split(hh,r))==r)[j])
        if j!=10 and not isolated:continue
        rec=dict(year=y,leader=r+1,tile=j+1,war=war,isolated=isolated,chosen=row['target'],passed=row['passed'])
        if isolated and mode!='vote':
            def internal(owner,tree,force,extra,branches):
                v=split(tree,r)
                return risk(owner,v,force*np.isin(roots(owner,v),list(branches)),extra,{r})[r]
            branches={r}|{a for a,b in h.parent.items() if b==r}
            before=internal(o,h,x,z,branches)
            after=internal(oo,hh,xx,zz,branches)
            rec.update(before=before,after=after)
            if after>before:
                # Counterfactual ballot only: freeze chair's internal risk for this conquest.
                saved=danger
                def adjusted(owner,tree,force,extra,leader,groups):
                    v=saved(owner,tree,force,extra,leader,groups)
                    if np.array_equal(owner,oo) and np.array_equal(force,xx):
                        v[0]=risk(owner,tree,force,extra,{r})[r]+before
                    return v
                danger=adjusted
                try:
                    original(o,h,x,z,r,y,used,direct,population)
                    alt=log.pop()
                    rec.update(alt=alt['target'],approved=alt['passed'])
                finally:danger=saved
        audit.append(rec)
    return ans
save(m.run(**args))
pd.DataFrame(log).to_csv(out/'votes.csv',index=False)
pd.DataFrame(audit).to_csv(out/'audit.csv',index=False)

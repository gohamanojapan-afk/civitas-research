"""Isolate availability of third-party offers. From longrun:
OPENBLAS_NUM_THREADS=1 python council/no_third.py simultaneous (or coalition).
Compare with asylum and independence_risk respectively.
"""
import sys
from pathlib import Path
variant=sys.argv[1]
assert variant in ('simultaneous','coalition')
sys.argv[1]='run'
if variant=='coalition':
    exec(Path('council/independence_risk.py').read_text().split('exec(code.replace')[0])
    exec(code.replace('ok=risk<=1','ok=eligible(risk)').split('    data=m.run(**args)')[0]+'    pass')
else:
    exec(Path('council/asylum.py').read_text().split("\nif action=='check':")[0])
out=Path('council/no_third')/variant
out.mkdir(parents=True,exist_ok=True)
original=rank
def rank(options):
    return original([q for q in options if q['kind']!='third'])
data=m.run(**args)
a,t,b,d=data
assert a.filter(regex='balance_error').abs().max().max()<1e-7
assert not (d.action=='asylum').any()
for y,rows in pd.DataFrame(actions).groupby('year'):
    ids=' '.join(rows.members).split()
    assert len(ids)==len(set(ids))
save(data)
for name,rows in [('votes',log),('actions',actions),('elections',elections),('reviews',reviews)]:
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
if variant=='simultaneous':
    for name in ['annual','tiles','battles','diplomacy']:
        print(name,(out/(name+'.csv')).read_bytes()==Path('council/peace',name+'.csv').read_bytes())

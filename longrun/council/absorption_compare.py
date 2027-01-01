"""From longrun: OPENBLAS_NUM_THREADS=1 python council/absorption_compare.py 10
Repeat in separate processes for 5, 1 and 0 (disabled)."""
import sys
from pathlib import Path
pct=int(sys.argv[1])
assert pct in (0,1,5,10)
sys.argv[1]='run'
exec(Path('council/independence_risk.py').read_text().split('exec(code.replace')[0])
code=code.replace('ok=risk<=1','ok=eligible(risk)')
setup,run=code.split('    data=m.run(**args)')
exec(setup+'    pass')
out=Path('council/absorption_compare')/str(pct)
out.parent.mkdir(exist_ok=True)
args.update(absorption=pct!=0,absorption_ratio=pct/100 if pct else .1)
original_bfs=m.bfs
@lru_cache(maxsize=32768)
def cached(j,bits):
    return original_bfs(j,np.frombuffer(bits,dtype=bool))
m.bfs=lambda j,mask:cached(int(j),mask.tobytes()).copy()
exec('if True:\n    data=m.run(**args)'+run)
if pct==10:
    for f in out.glob('*.csv'):
        assert f.read_bytes()==(Path('council/independence_risk')/f.name).read_bytes(), f
    print('baseline exact')

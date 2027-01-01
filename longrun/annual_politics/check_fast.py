import pandas as pd, time
import civitas_annual_politics as m
from fast_annual import install
old=m.negotiate_after_defeat
for s in [.4,.45,.5]:
 m.negotiate_after_defeat=old
 start=time.monotonic()
 a=m.run(years=15,initial=(m.P0,m.K0),independence_threshold=s)
 t1=time.monotonic()-start
 install()
 start=time.monotonic()
 b=m.run(years=15,initial=(m.P0,m.K0),independence_threshold=s)
 t2=time.monotonic()-start
 for x,y in zip(a,b):pd.testing.assert_frame_equal(x,y,check_exact=True)
 print('exact 15-year regression',s,t1,t2,flush=True)

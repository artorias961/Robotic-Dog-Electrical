"""Bound prospective shared-switch current before branch protection reacts."""
from pathlib import Path
import csv,itertools
import numpy as np
from scipy.integrate import solve_ivp
root=Path(__file__).resolve().parent/'Results'
with (root/'KiPI.csv').open() as f:
 drops={r['Load']:float(r['drop_mV_20C']) for r in csv.DictReader(f) if r['Net']=='/PLEG'}
with (root/'Leg-pulse.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['port','fault_ohm','loop_uH','local_uF','response_us','peak_prospective_U14_A','min_PLEG_V','crosses_nominal_fast_threshold','above_3x_limit_us'])
 for j,r,l,c,delay in itertools.product(range(4,8),[.01,.5,2],[.2,1,3],[2.5,5],[1,2,4]):
  # 5.10 V stiff rail through 45 mOhm U14. Linearized pre-trip interval only.
  path=.045; branch=.085+.045+.004+drops['U'+str(j+14)]/.5/1000
  def rhs(t,y):
   v,i=y;return [((5.1-v)/path-i-1.5)/c,(v-i*(r+branch))/(l+3.76)]
  a=solve_ivp(rhs,(0,delay),[5.1-2*path,.5],t_eval=np.linspace(0,delay,401),rtol=1e-7,atol=1e-9)
  assert a.success
  v=a.y[0];i=(5.1-v)/path
  w.writerow([j,r,l,c,delay,round(i.max(),3),round(v.min(),4),i.max()>=2.01*2.899,round(sum(i[:-1]>3*2.899)*delay/400,3)])



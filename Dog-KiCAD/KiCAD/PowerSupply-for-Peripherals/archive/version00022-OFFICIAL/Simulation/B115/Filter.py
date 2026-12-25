"""Single leg load transition, with 560 uF load capacitor, constant input, idealized TPS2553 limited source and diode."""
import csv,itertools
from pathlib import Path
from scipy.integrate import solve_ivp
p=Path(__file__).resolve().parent/'Results'
with (p/'LegLC.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['L_uH','C_effective_uF','input_V','path_ohm','limit_A','min_step_V','max_release_V','peak_A','below_4V75','above_5V25'])
 for L,C,(vs,R),ilim in itertools.product([3.76,4.7,5.64],[478,505,600,700,772],[(4.892,.235),(5.0,.17),(5.18,.135)],[.586,.649,.720]):
  # Time in us. Step load applied for 400 us then removed. No cable or input dynamics.
  def rhs(t,y):
   i,v=y;load=.5*max(0,min(1,t/5,(405-t)/5))
   di=(vs-v-R*i)/L
   if i>=ilim:di=min(0,di)
   if i<=0:di=max(0,di)
   return di,(i-load)/C
  a=solve_ivp(rhs,[0,800],[0,vs],max_step=1,rtol=1e-5,atol=1e-8)
  assert a.success
  lo=a.y[1].min();hi=a.y[1].max()
  w.writerow([L,C,vs,R,ilim,round(lo,4),round(hi,4),round(a.y[0].max(),4),lo<4.75,hi>5.25])

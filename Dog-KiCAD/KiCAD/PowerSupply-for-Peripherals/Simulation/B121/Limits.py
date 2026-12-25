"""J3 current limits with tolerances. U6 and U11 share by on-resistance. Uniform spreads, no yield claim."""
import csv
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent/'Results';rng=np.random.default_rng(119);N=200000;u=lambda a,b:rng.uniform(a,b,N)
rows=[]
for name,rlim,rbrk in(('B1.18 412 / 1050',412,1050),('B1.19 249 / 953',249,953)):
    lim=1486/rlim*u(.92,1.08)*u(.99,1.01);r1,r2=u(28,45),u(28,45);b1,b2=(3334/rbrk*u(.9,1.1)*u(.99,1.01) for _ in range(2))
    brk=np.minimum(b1*(r1+r2)/r2,b2*(r1+r2)/r1);first=np.minimum(lim,brk)
    rows.append([name,round(1486/rlim,3),round(2*3334/rbrk,3),round(first.min(),3),round(np.percentile(first,1),3),round(first.max(),3),round(100*np.mean(first>5),2),round(100*np.mean(first>3),2),round(100*np.mean(lim<brk),1)])
with (out/'Limits.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('setting,limiter_nominal_A,breaker_pair_nominal_A,lowest_A,p1_A,highest_A,carries_5A_pct,carries_3A_pct,limiter_acts_first_pct'.split(','));w.writerows(rows)
for r in rows:print(r)

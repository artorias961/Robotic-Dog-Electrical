"""Leg port charging while U14 ramps PLEG. TPS2553-1 turns on near 2.35-2.45 V and is assumed to need 3 ms of continuous limiting to latch."""
import csv
from pathlib import Path
out=Path(__file__).resolve().parent/'Results';out.mkdir(exist_ok=True)
def limited(C,il,load,slew,vu=2.45):
    v=t=0.;dt=2e-6;run=worst=0.
    while t<.05:
        vin=min(5.18,vu+slew*t);want=(vin-v)/.1;i=max(0.,min(il,want));run=run+dt if want>=il else 0.;worst=max(worst,run)
        v=max(0.,v+(i-(load if v>.3 else 0.))/C*dt);t+=dt
        if vin>=5.18 and want<il*.98 and t>.004+(5.18-vu)/slew:break
    return worst*1e3
rows=[]
for C in(242e-6,291e-6):
    for il in(.586,.649):
        for slew in(60.,91.,150.,250.):
            for load in(0,.05,.1,.15,.2,.25,.3,.35,.5):rows.append([round(C*1e6),il,slew,load,round(limited(C,il,load,slew),3)])
with (out/'LegStart.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['C_uF','limit_A','PLEG_slew_V_per_s','load_A','longest_limiting_ms']);w.writerows(rows)
for load in(0,.1,.15,.2,.25,.3,.35,.5):print('load %.2f A, longest limiting %.2f ms (latch possible from 3 ms)'%(load,max(r[4] for r in rows if r[3]==load)))

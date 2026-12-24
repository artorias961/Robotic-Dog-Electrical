"""B1.9 conditional voltage budget. Run with Python 3. No trim or measured constants."""
from pathlib import Path
import csv
def raw(s):
    # +/-0.1% initial, opposite TCR of 10 ppm/K over 100 K
    return (.600+s*.009)*(1+7.5*((1+s*.001)/(1-s*.001))**2)
cases=[
    ('B1.8 prior low',4.92329,5,3,45,16,20,0),
    ('B1.9 nominal',raw(0),5,3,28.2,16,20,0),
    ('B1.9 low',raw(-1),5,3,45,16,20,0),
    ('B1.9 low hot fuse allocation',raw(-1),5,3,45,22,14,-30),
    ('B1.9 high unloaded',raw(1),0,0,45,22,14,30),
    ('Outside budget - excess lead loss',raw(-1),5,3,45,22,30,0)]
with Path(__file__).with_name('Power-budget.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Case','Raw V','Shared A','J3 A','Each switch mOhm','F3 mOhm','Remaining effective mOhm','Other error mV','CN2 V','Within 4.75-5.25'])
    for i,(case,v,a,j,r,fuse,other,error) in enumerate(cases):
        at_load=v-(a*r/2+j*(fuse+other)-error)/1000
        ok=4.75<=at_load<=5.25
        assert ok == (1<=i<=4)
        w.writerow([case,round(v,6),a,j,r,fuse,other,error,round(at_load,6),ok])

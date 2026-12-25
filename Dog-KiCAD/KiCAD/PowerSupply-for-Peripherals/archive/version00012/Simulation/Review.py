"""SMCJ26CA family sensitivity, plus review flags. No release by simulation."""
from pathlib import Path
import csv,numpy as np
from scipy.integrate import solve_ivp
out=Path(__file__).resolve().parent/'Results'
def rows(name):
 with (out/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
with (out/'D1.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['L_uH','R_ohm','C_uF','knee_V','peak_PRE24_V','peak_D1_A','energy_mJ','above_reference_current'])
 for x in rows('Hotplug-unclamped'):
  l,r,c=map(float,list(x.values())[:3])
  for knee in (28.9,31.9):
   def clamp(v):return np.maximum(0,v-knee)*35.7/(42.1-knee)
   # Time in us. First 12 LC radians cover first ringing peak.
   def rhs(t,y):
    i,v,e=y;id1=clamp(v)
    return [(24-r*i-v)/l,(i-id1)/c,v*id1/1000]
   stop=12*np.sqrt(l*c)
   sol=solve_ivp(rhs,[0,stop],[0,0,0],rtol=1e-7,atol=1e-9,max_step=stop/600)
   assert sol.success
   peak=sol.y[1].max();ip=clamp(peak)
   w.writerow([l,r,c,knee,round(peak,3),round(ip,3),round(sol.y[2,-1],5),ip>35.7])
flags=['HOLD for hardware, fault and transient verification. See README.md.']
ti=rows('TI-start');dyn=rows('Dynamic')
assert len(ti)==18 and len(dyn)==30 and len(rows('D1'))==54
for x in ti:
 if 'INCOMPLETE' in x['status'] or (x['status']=='PG high')!=(x['load'] in ['defer','resistive']):
  flags.append(' '.join([x['switch'],x['load'],x['uF']+'uF',x['status']]))
for u,(lo,hi) in dict(U1=(11.4,12.6),U2=(4.75,5.25),U3=(3.135,3.465),U13=(4.75,5.25)).items():
 tests=[x for x in dyn if x['rail']==u]
 flags.append(f"{u} surrogate excursions outside {lo}-{hi} V in {sum(float(x['min_remote'])<lo or float(x['max_remote'])>hi for x in tests)}/{len(tests)} cases")
flags.append('D1 peak V across reference scenarios '+str(max(float(x['peak_PRE24_V']) for x in rows('D1'))))
(out/'Review.txt').write_text('\n'.join(flags)+'\n')
print(*flags,sep='\n')

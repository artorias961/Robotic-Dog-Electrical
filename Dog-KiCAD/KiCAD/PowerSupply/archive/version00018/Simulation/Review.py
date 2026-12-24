"""SMCJ26CA family sensitivity, plus review flags. No release by simulation."""
from pathlib import Path
import csv,numpy as np
from scipy.integrate import solve_ivp
out=Path(__file__).resolve().parent/'Results'
def rows(name):
 with (out/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
with (out/'D1.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['L_uH','R_ohm','C_uF','knee_V','peak_PRE24_V','peak_D1_A','energy_mJ','above_reference_current','each_R_mJ'])
 for x in rows('Hotplug-unclamped'):
  l,r,c=map(float,list(x.values())[:3])
  for knee in (28.9,31.9):
   def clamp(v):return np.maximum(0,v-knee)*35.7/(42.1-knee)
   # Time in us. First 12 LC radians cover first ringing peak.
   def rhs(t,y):
    i,v,e,vc,er=y;id1=clamp(v);ir=(v-vc)/.5
    return [(24-r*i-v)/l,(i-id1-ir)/c,v*id1/1000,ir/18,ir*ir*.5/3000]
   stop=max(100,12*np.sqrt(l*(c+18)))
   sol=solve_ivp(rhs,[0,stop],[0]*5,rtol=1e-7,atol=1e-9,max_step=stop/600)
   assert sol.success
   peak=sol.y[1].max();ip=clamp(peak)
   w.writerow([l,r,c,knee,round(peak,3),round(ip,3),round(sol.y[2,-1],5),ip>35.7,round(sol.y[4,-1],5)])
import itertools,math
with (out/'Sequence.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['device','cap_fraction','PG_level_factor','VEN_V','added_delay_ms_after_PG_release'])
 for (u,v,rr,c),cf,scale,ven in itertools.product([('U15',2.79,107.67,1),('U12',2.98,104.05,0),('U17',3.0,109.09,.1)],[.6,1,1.1],[.95,1,1.05],[1.18,1.2,1.23]):
  w.writerow([u,cf,scale,ven,round(-rr*c*cf*math.log(1-ven/(v*scale)),3)])
with (out/'Source.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['source','open_V','loop_ohm','loaded_at_5A_V','nominal_cold_start_and_run','within_24V_1pct_both','qualified'])
 for name,v in [('PSU',24),('6S example full',25.2),('6S example low',18),('7S example full',29.4),('7S example low',21)]:
  for r in [0,.02,.1,.25]:
   low=v-r*5;w.writerow([name,v,r,low,20.4<=v<25.2 and 19.1<low,23.76<=low<=v<=24.24,False])
with (out/'Leg-limit.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['R_kohm','min_A','typ_A','max_A','three_at_half_plus_limit_A','group_89pct_A'])
 for r in [39.798,40.2,40.602]:
  w.writerow([r,*[round(x,4)for x in (25.23/r**1.016,23.95/r**.977,22.98/r**.94,1.5+22.98/r**.94,2.899*.89)]])
flags=['HOLD for hardware, fault and transient verification. See README.md.']
ti=rows('TI-start');dyn=rows('Dynamic')
assert len(ti)==18 and len(dyn)==30 and len(rows('D1'))==54
for x in ti+rows('TI-extra'):
 if 'INCOMPLETE' in x['status'] or (x['status']=='PG high')!=(x['load'] in ['defer','resistive']):
  flags.append(' '.join([x['switch'],x['load'],x['uF']+'uF',x['status']]))
for u,(lo,hi) in dict(U1=(11.4,12.6),U2=(4.75,5.25),U3=(3.135,3.465),U13=(4.75,5.25)).items():
 tests=[x for x in dyn if x['rail']==u]
 flags.append(f"{u} surrogate excursions outside {lo}-{hi} V in {sum(float(x['min_remote'])<lo or float(x['max_remote'])>hi for x in tests)}/{len(tests)} cases")
for t in (1,2,4):
 cases=[x for x in rows('Leg-pulse') if float(x['response_us'])==t]
 assert len(cases)==72
 flags.append(f"Leg fast threshold crossed in {sum(x['crosses_nominal_fast_threshold']=='True' for x in cases)}/{len(cases)} cases at assumed {t} us")
flags.append('D1 damped PRE24 peak V across reference scenarios '+str(max(float(x['peak_PRE24_V']) for x in rows('D1'))))
(out/'Review.txt').write_text('\n'.join(flags)+'\n')
print(*flags,sep='\n')

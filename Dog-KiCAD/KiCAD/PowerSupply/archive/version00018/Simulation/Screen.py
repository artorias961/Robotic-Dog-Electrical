"""B1.13 supplemental engineering screens. All unmeasured inputs below are scenarios."""
from pathlib import Path
import csv,math,itertools
import numpy as np
from scipy.integrate import solve_ivp
p=Path(__file__).resolve().parent/'Results'
def save(name,cols,rows):
 with open(p/(name+'.csv'),'w',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split(','));w.writerows(rows)
def read(name):return list(csv.DictReader(open(p/(name+'.csv'))))
rails=[('12V',12.06,5,6.8,88),('PC',5.10,3,3.3,88),('3V3',3.384,3,2.2,88),('legs',5.10,2,3.3,88)]
# Optimistic single-cycle charge deficit. Delay then inductor slews at maximum physically available slope.
rows=[];over=[]
for n,v,I,L,C in rails:
 for f,lf,delay,step in itertools.product([.25,.5,.8],[.8,1,1.2],[.5,2,5],[.25,.5,1]):
  i=step*I;c=C*f;l=L*lf
  ripple=v*(1-v/24)/(l*.5)
  fall=(i*delay+.5*i*i*l/(24-v))/c+.004*i
  rise=(i*delay+.5*i*i*l/v)/c+.004*i
  rows.append([n,step,f,lf,delay,round(v-fall,4),round(v+rise,4),round(ripple,3),round(1000*ripple*(1/(8*.5*c)+.004),2)])
 for q in [0,.25,.5,.75,1,1.1,1.25,1.5]:
  limit={'PC':3.654,'12V':5.973,'legs':2.899,'3V3':3.654}[n]
  over.append([n,q,round(I*q,3),limit,I*q>limit,I*q>limit*.89])
save('Load-step','rail,step_fraction,C_fraction,L_fraction,delay_us,raw_step_up_min_V,raw_release_max_V,inductor_pp_A,est_ripple_mVpp',rows)
save('Overload','rail,fraction,A,nominal_switch_A,over_nominal,over_89pct',over)
# Raw source-side LC without TVS, eFuse or PSU current limiting. This is the stress to suppress.
rows=[]
for L,R,C in itertools.product([.2,1,3],[.025,.1,.25],[1,5,20]):
 def ode(t,y):return [(24-y[1]-R*y[0])/L,y[0]/C]
 a=solve_ivp(ode,[0,100],[0,0],rtol=1e-8,atol=1e-9,max_step=.05)
 rows.append([L,R,C,round(a.y[1].max(),3),round(a.t[a.y[1].argmax()],2),round(a.y[0].max(),2)])
save('Hotplug-unclamped','cable_uH,series_ohm,upstream_uF,raw_peak_V,time_us,ideal_source_peak_A',rows)
save('Input-sweep','input_V,nominal_rising,nominal_falling',[[round(v,2),20.4<=v<25.2,19.1<v<=24.7] for v in np.linspace(0,30,301)])
# Deterministic corners plus independent uniform sensitivity samples. No yield estimates.
rng=np.random.default_rng(112)
def u(a,b):return rng.uniform(a,b,10000)
rows=[];cables=[]
for n,v,I,L,C in rails:
 raw=u(.591,.609)*(1+(v/.6-1)*u(.999,1.001)/u(.999,1.001))
 sw1,sw2=u(28,45),u(28,45)
 hot=sw1*sw2/(sw1+sw2) if n!='legs' else sw1
 t=u(20,90)
 r={'PC':4,'12V':5.52,'3V3':6.38,'legs':12.751}[n]*(1+.00393*(t-20))
 dev=(u(2.7,5.5) if n!='legs' else (u(85,160)+u(45,75))/4)+(u(7,12) if n=='12V' else 0)
 terminal=raw-I*(r+hot+dev)/1000
 remote=terminal-(.5 if n=='legs' else I)*u(3,20)/1000+u(-.03,.03)
 lo,hi={'PC':(4.75,5.25),'12V':(11.4,12.6),'3V3':(3.135,3.465),'legs':(4.75,5.25)}[n]
 rows.append([n,len(raw),*[round(x,4) for x in np.percentile(remote,[0,1,50,99,100])],sum(remote<lo),sum(remote>hi),lo,hi])
 if n=='3V3':
  for length,awg,contact in itertools.product([.1,.25,.5,1],[14,16,18,20],[4,10,20]):
   rc=2*length*{14:8.286,16:13.17,18:20.95,20:33.31}[awg]*1.2358+contact
   end=float(next(q['V_at_pads_80Cu_low_ref'] for q in read('Rails') if q['J']=='8'))-3*rc/1000
   cables.append([length,awg,contact,round(rc,3),round(end,4),round(end-.03,4),end-.03>=lo])
save('Sensitivity','rail,trials,min,p01,median,p99,max,low_count,high_count,low_screen,high_screen',rows)
save('J8-cable','one_way_m,AWG,joints_mOhm,loop_mOhm_80C,end_V,end_less30mV,within_5pct',cables)
# Thermal linear superposition at identical dissipations, with high-temperature loss scenario separate
rows=[]
for r in read('Thermal'):
 if float(r['ambient_C'])!=40:continue
 for ta in [0,25,40,60]:
  vals=[round(float(r[k])-40+ta,2) for k in ['peak_board_C','RT1','RT2','RT3']]
  rows.append([r['sink_K_W'],r['interface_W_m2K'],r['h_W_m2K'],r['coverage_power'],r['case'],ta,*vals,any(x>=lim for x,lim in zip(vals[1:],[61.87,71,74.23]))])
save('Ambient','sink_K_W,hc,h,coverage,case,ambient_C,board_C,RT1_C,RT2_C,RT3_C,inhibit',rows)
# FFT of ideal pulsed input currents at 500 kHz, no PCB transfer function.
rows=[];t=np.arange(4096)/4096
for name,ph in [('aligned',[0]*4),('spaced',[0,.25,.5,.75]),('arbitrary',[.3,.43,.16,.71])]:
 y=np.zeros_like(t)
 for (_,v,i,l,c),offset in zip(rails,ph):
  d=v/24;f=(t+offset)%1
  y+=np.where(f<d,i+v*(1-d)/(l*.5)*(f/d-.5),0)
 a=np.abs(np.fft.rfft(y-y.mean()))*2/len(y)
 for h in range(1,41):rows.append([name,h,h*.5,round(a[h],4),round(np.std(y),3)])
save('Spectrum','phase,harmonic,MHz,input_A_peak,AC_total_rms_A',rows)
# Branch selectivity and PC synthetic boot profile.
rows=[]
for j,siblings,resistance in itertools.product(range(4,8),[.15,.5],[.01,.5,2,3,5]):
 demand=5.1/(resistance+.235)
 rows.append([j,siblings,resistance,round(demand,3),round(min(demand,22.98/39.798**.94)+3*siblings,3),min(demand,22.98/39.798**.94)+3*siblings>=2.899*.89,'post-response only, latch timing unverified'])
save('Leg-fault','port,each_sibling_A,fault_ohm,prospective_A,group_A,breaker_risk,conclusion',rows)
rows=[]
for ms,i in [(0,0),(5,.2),(40,1.6),(75,2),(120,3),(250,1.6),(450,2.6),(600,1.6)]:
 rows.append([ms,i,round(5.005805-i*.039433-.030,4)])
save('Boot-envelope','ms_after_PG,assumed_A,steady_low_CN2_V',rows)
print('Sensitivity trials, ideal switches, unclamped LC, ambient and load envelopes complete.')



from pathlib import Path
import numpy as np, csv,math
from scipy.integrate import solve_ivp
p=Path(__file__).parent
def write(name,header,rows):
 with (p/(name+'.csv')).open('w',newline='')as f:
  w=csv.writer(f);w.writerow(header.split(','));w.writerows(rows)
il=1460/374+.11;ic=3334/1050
print('ILPC and channel breaker A',il,ic)
vr=[];cr=max(float(t.split()[-1])for t in (p/'copper.txt').read_text().splitlines()if t.startswith('mV 20C'))
for case,raw,rs,t,u,cab,con,noise in [('typical',5.1,28.2,25,2.7,1.7,3,0),('hot allocated',5.005805,45,80,5.5,2.5,4,30),('contact degradation',5.005805,45,80,5.5,2.5,10,30),('excessive path',5.005805,45,80,5.5,12,15,30)]:
 cu=cr*(1+.00393*(t-20));r=cu+u+cab+con;cn=raw-(3*rs/2+3*r+noise)/1000
 vr.append([case,raw,rs,t,round(cu,4),u,cab,con,noise,round(r,4),round(cn,5),r<=20,cn>=4.75]);print(vr[-1])
write('Voltage','case,raw_V,each_shared_mOhm,copper_C,board_mOhm,U12_mOhm,wire_mOhm,contacts_mOhm,error_mV,branch_mOhm,CN2_V,R_pass,V_pass',vr)
# Nominal ramp sensitivities following enable. External loads are isolated until secondary PG on the two paired rails.
rows=[]
for name,v,I,cap,slew,limit in [('12V READY wait',12.06,0,11,.20,3334/953),('PC READY wait',5.1,0,11,.2,ic),('U15',12.06,5,1,.209,1460/249+.11),('U12',5.1,3,1,.209,il),('U14',5.1,2,1,.091,3334/1150),('3V3 READY wait',3.384,0,11,.2,3334/953),('U17',3.384,3,1,.209,il)]:
 for external in ([0] if I==0 else [0,470,2200]):
  for f in [0,.5,1]:
   imax=I*f+(cap+external)*slew*.001
   rows.append([name,external,f,round(v/slew,3),round(imax,4),round(limit,4),imax>limit])
write('Startup','stage,external_uF,load_fraction_during_ramp,ramp_ms,stage_A,nominal_limit_A,over_threshold',rows)
rows=[]
for rail,it,lim in [('12V',5,3334/953),('PC',3,ic),('3V3',3,3334/953)]:
 for i in [it,it+.5,it+1,it+1.5]:
  for frac in [.5,.55,.6,.65]:
   for mult in [1,.89]:
    a=i*frac;b=i-a
    rows.append([rail,i,frac,mult,round(a,3),round(b,3),round(lim*mult,3),a>lim*mult])
write('Sharing','rail,pair_A,larger_fraction,threshold_factor,larger_A,smaller_A,test_threshold_A,trip_risk',rows)
rows=[]
for name,V,lim,up in [('U12',5,il,2*ic),('U17',3.384,il,2*3334/953),('U15',12,1460/249+.11,2*3334/953)]:
 for r in [2.4,2,1.67,1.25,1.1,1,.75,.5,.1,.01]:
  i=min(lim,V/(r+.0055));v=r*i;loss=i*(V-v)
  rows.append([name,r,round(i,4),round(v,4),round(loss,3),round(loss*10,2),i>up])
write('Limiter','switch,fault_ohm,limit_A,load_V,switch_W,energy_if_10ms_mJ,over_paired_nominal',rows)
# Transient prospective fault response, DC link storage, bounded source.
# states raw V, protected V, fault branch A. Times in us, C in uF, L in uH.
fault=[]
for r in [.005,.1,.6,1.1]:
 for legs in [0]:
  for L in [.1,.5,2]:
   for delay in [0,5,25]:
    rp=.022;rc=.012;v0=5.1
    def deriv(t,x):
     raw,bus,i=x
     a=max(0,(raw-bus)/rp)
     supply=min(7,max(0,(v0-raw)/.01))
     return [(supply-a)/48,(a-legs-i)/11,(bus-i*(rc+r))/L]
    x0=[v0-.01*(legs+3),v0-(rp+.01)*(legs+3),3.]
    sol=solve_ivp(deriv,[0,45],x0,max_step=.05,rtol=1e-6,atol=1e-8)
    t=sol.t;raw,bus,i=sol.y;shared=(raw-bus)/rp
    def cross(y,lim):
     a=np.flatnonzero(y>=lim);return t[a[0]]if len(a) else np.inf
    # Indicative thresholds and timing only. Stop at first response or low bus.
    candidates={'shared breaker':cross(shared,2*ic*1.2)+delay+2,'shared scalable':cross(shared,2*ic*2.01)+.5,'U12 fast':cross(i,86.4)+.4,'bus below 4.75 V':cross(-bus,-4.75),'no event in window':45}
    when=min(candidates,key=candidates.get)
    def time(k):return round(candidates[k],3)if candidates[k]<45 else ''
    fault.append([r,legs,L,delay,when,round(candidates[when],3),time('shared breaker'),time('shared scalable'),time('U12 fast'),time('bus below 4.75 V')])
write('Transient','ohm,legs_A,loop_uH,added_blank_us,first_indicator,time_us,prospective_shared_CB_us,prospective_shared_fast_us,prospective_U12_fast_us,prospective_bus_low_us',fault)
print('examples',fault[12],fault[32])
# input overvoltage ramp screening
rows=[]
for slope in [.01,.1,.25,.5,1]:
 for ov in [25.2,1.224*(1+20*1.001/.999)+.031]:
  v=ov+slope*14
  rows.append([slope,round(ov,4),round(v,4),v>28,v>32])
write('Input','ramp_V_per_us,trip_V,source_after_14us_V,over_28,over_32',rows)
# U4 and U12 stress envelopes, no claim of thermal shutdown time
rows=[]
for demand in [4.67,5.5,6,8,12]:
 for vout in [23,12,0]:
  lim=18/3.09
  active=demand>lim
  rows.append([demand,vout,round(lim,3),active,round((24-vout)*lim,2) if active else '',round((24-vout)*lim*.162,3) if active else ''])
write('Input-limit','demand_A,held_bus_V,nominal_limit_A,would_limit,instantaneous_W,energy_J_if_162ms',rows)
rows=[]
for rail,v,rt in [('12V',12.06,68000),('5V',5.1,22000),('3.3V',3.384,12000)]:
 for name,thr in [('inhibit',1.09),('restart',1.20)]:
  for scale in [.97,1,1.03]:
   res=rt/(v*scale/thr-1-rt/1e4)
   rows.append([rail,name,scale,round(1/(1/298.15+math.log(res/100000)/4250)-273.15,2)])
write('NTC','rail,event,voltage_fraction,temperature_C',rows)

rows=[]
for C in [40,60,80,120,160]:
 for I in [6,12,24]:
  v=1.224*(1+20*1.001/.999)+.031+14*I/C
  rows.append([C,I,round(v,3),v>28,v>32])
write('Reservoir','effective_uF,net_charge_A,peak_after_14us_V,over_operating,over_absolute',rows)
rows=[]
for name,v,i,l in [('U1',12.06,5,6.8),('U2',5.1,3,3.3),('U3',3.384,3,2.2),('U13',5.1,2,3.3)]:
 for factor in [1,.8]:
  ripple=v*(1-v/24)/(l*factor*.5)
  rows.append([name,factor,round(ripple,3),round(i+ripple/2,3),round(i-ripple/2,3)])
write('Ripple','device,L_factor,ripple_pp_A,peak_A,valley_A',rows)



rows=[]
for name,v,I,slew,lim in [('U15',12.06,5,.209,1460/249+.11),('U12',5.1,3,.209,il),('U14',5.1,2,.091,3334/1150),('U17',3.384,3,.209,il)]:
 for rate in [.75,1,1.25]:
  for C in [470,2200,2640]:
   for mode in ['deferred','resistive','constant current']:
    t=v/(slew*rate);ic=(C+1)*slew*rate/1000
    load=0 if mode=='deferred' else I
    avg=v*(ic/2+load/(6 if mode=='resistive' else 2))
    rows.append([name,C,mode,rate,round(t,2),round(ic,4),round(ic+load,4),round(lim,4),round(.89*lim,4),ic+load>lim,ic+load>.89*lim,round(avg,3),round(avg*t,2)])
write('RampStress','device,external_uF,load,rate_factor,ramp_ms,cap_A,peak_A,nom_limit_A,test_limit_A,nom_exceeded,test_exceeded,mean_switch_W,energy_mJ',rows)



fault=[]
for r in [.005,.1,.6,1.1]:
 for legs in [0]:
  for L in [.1,.5,2]:
   for delay in [0,5,25]:
    rp=.022;rc=.012;v0=3.384
    def deriv(t,x):
     raw,bus,i=x
     a=max(0,(raw-bus)/rp)
     supply=min(7,max(0,(v0-raw)/.01))
     return [(supply-a)/48,(a-legs-i)/11,(bus-i*(rc+r))/L]
    x0=[v0-.01*(legs+3),v0-(rp+.01)*(legs+3),3.]
    sol=solve_ivp(deriv,[0,45],x0,max_step=.05,rtol=1e-6,atol=1e-8)
    t=sol.t;raw,bus,i=sol.y;shared=(raw-bus)/rp
    def cross(y,lim):
     a=np.flatnonzero(y>=lim);return t[a[0]]if len(a) else np.inf
    # Indicative thresholds and timing only. Stop at first response or low bus.
    candidates={'shared breaker':cross(shared,2*(3334/953)*1.2)+delay+2,'shared scalable':cross(shared,2*(3334/953)*2.01)+.5,'U17 fast':cross(i,86.4)+.4,'bus below 3.135 V':cross(-bus,-3.135),'no event in window':45}
    when=min(candidates,key=candidates.get)
    def time(k):return round(candidates[k],3)if candidates[k]<45 else ''
    fault.append([r,legs,L,delay,when,round(candidates[when],3),time('shared breaker'),time('shared scalable'),time('U17 fast'),time('bus below 3.135 V')])
write('Transient-J8','ohm,legs_A,loop_uH,added_blank_us,first_indicator,time_us,prospective_shared_CB_us,prospective_shared_fast_us,prospective_U17_fast_us,prospective_bus_low_us',fault)


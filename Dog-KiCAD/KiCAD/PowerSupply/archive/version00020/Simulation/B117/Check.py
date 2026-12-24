"""B1.17 targeted screens. No physical qualification or vendor fault model."""
from pathlib import Path
import numpy as np,math,csv,sys,subprocess,hashlib
from scipy.integrate import solve_ivp
base=Path(__file__).resolve().parent
d=base.parent.parent
out=base/'Results'
out.mkdir(exist_ok=True)
expected={'PowerSupply.kicad_sch': '7088cdbef1f21c68f80dc780f42110c1e0e42b5ec4dd4b0e8d6bc349ac67f99e', 'PowerSupply.kicad_pcb': '9258a5976d47550214df012538fe1bfd1416ba4e574e441e6385ef710ee45953', 'PowerSupply.kicad_pro': '55532e62cecf844839feb5c739741eae051a7581d239437313f1417e478fe42a', 'BOM.csv': '7fbb2e23a7ccf3588d28ab7845ccd7dbf0aa4fe47e64a7eb5659404bd0fff994', 'JLC-BOM.csv': '2096c38805186853e0cad5996af6fc7db52247632002747e27911bdba4f7aad5', 'JLC-CPL.csv': '577e922946f21380215655adbfde17169c253f546a1b939ec57292ed9e83ae2f', 'Secondary-BOM.csv': 'd547a9aa9e0f11a60ca80ea3be81be5c646a1cad48b9f4e96be1dd3e80b16e9b'}
for n,h in expected.items():
 if hashlib.sha256((d/n).read_bytes()).hexdigest()!=h:raise SystemExit('Model inputs changed. Review '+n)
if '--summary' not in sys.argv:
 k='C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
 for cmd,ext in [(['sch','erc'],'sch'),(['pcb','drc','--refill-zones','--schematic-parity'],'pcb')]:
  subprocess.run([k,*cmd,'--exit-code-violations','-o',str(out/(ext+'.txt')),str(d/('PowerSupply.kicad_'+ext))],check=True)
 for name in ['Step','Filter']:subprocess.run([sys.executable,str(base/(name+'.py'))],check=True)
lines=['B1.17 engineering hold. Numerical screens only.','Assumed 2.50 V reference, ideal comparators, no external load capacitance.']
def rows(n):
 with open(out/n) as f:return list(csv.DictReader(f))
dyn=rows('Dynamic.csv')
assert len(dyn)==30
for r in ['U1','U2','U3','U13']:
 a=[float(i['min_remote'])for i in dyn if i['rail']==r]
 b=[float(i['max_remote'])for i in dyn if i['rail']==r]
 lines.append(f'{r} averaged ngspice envelope {min(a):.4f} to {max(b):.4f} V. Assumed bandwidth, no loop margin claim.')
a=rows('LegLC.csv')
assert len(a)==135
lines.append('Branch LC step, 182-291 uF, 0 to 0.50 A, no cable. %.4f to %.4f V.'%(min(float(i['min_step_V'])for i in a),max(float(i['max_release_V'])for i in a)))
for i in [0,.025,.05,.1,.2]:
 t=.291*5.18/(.586-i)
 lines.append(f'Leg startup with {i:.3f} A immediate load at 291 uF, 0.586 A limit and 5.18 V takes {t:.3f} ms vs 3 ms minimum. '+('Over' if t>=3 else 'Under'))
lines.append('U14 first-order trip %.3f A. Assuming -10%% plus 1%% resistor, %.3f A above 4 x 0.720 A. Verify common rail inrush, breaker spread and timing.'%(3338/953,3338/953*.9/1.01-2.88))
for v in [5.7,6,8]:
 lines.append('SLEG 5.10 to %.2f V, RC crossing %.2f us plus comparator, latch and disconnect delays.'%(v,12.4*10/22.4*math.log((v-5.1)/(v-5.6))))
hot=68*12.4/36.75
cold=68*48.1/1.05
lines.append('RT hot below %.2f kohm (~%.1f C for 4250 K), cold/open above %.1f kohm. 100 nF bypass.'%(hot,1/(1/298.15+math.log(hot/100)/4250)-273.15,cold))
vfinal=2.5*100/135.7
lines.append('J8 UV %.3f V. At 2.69 V U26 sees %.3f V vs 2.50 V. Common latch expected after arming.'%(2.5*26.7/22,2.69*22/26.7))
for low in [0,.4]:
 lines.append('CHECK low %.2f V, U27 arming %.1f ms from a discharged 10 uF at nominal C. No thermal/UV action during blanking.'%(low,-10*35.7*100/135.7*math.log(1-(2.5+low)/2/vfinal)))
lines.append('Stored charge only. Linear RLC, copper/contact/short R swept 10-50 mOhm, bank C at +20%, no source contribution. Not a device or harness rating.')
with (out/'Pulse.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['Port','Loop_uH','R_mOhm','Peak_A','I2t_A2s','Each_R111_113_mJ'])
 for port,v,c,small,esr in [('J2',12.06,2016,52.8,.11),('J3',5.1,3600,481.2,.006),('J8',3.384,5400,601.2,.004),('J4-J7 each',5.18,264,26.4,.015)]:
  peaks=[];energy=[]
  for L in [.2,.5,1,3]:
   for R in [.01,.025,.05]:
    # us, uF, uH. ESR of local ceramic branch estimated at 2 milliohm.
    def rhs(t,y):
     i,u,z,e,q=y
     ib=(u-z+.002*i)/(esr+.002)
     return [(z-.002*(i-ib)-R*i)/L,-ib/c,-(i-ib)/small,i*i,ib*ib]
    a=solve_ivp(rhs,[0,4000],[0,v,v,0,0],method='Radau',rtol=1e-7,atol=1e-9)
    assert a.success
    peak=max(a.y[0]);en=a.y[4,-1]*.33/9/1000 if port=='J2' else 0
    w.writerow([port,L,R*1000,round(peak,2),round(a.y[3,-1]*1e-6,5),round(en,2)])
    peaks.append(peak);energy.append(en)
  lines.append(f'{port} peak {min(peaks):.1f} to {max(peaks):.1f} A.'+(f' Max per resistor {max(energy):.2f} mJ with equal sharing.' if port=='J2' else ''))
lines.append('Hold for pulse ratings, startup sequencing, latch and thermal tests. See Pre-order-review.md.')
(out/'Review.txt').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))


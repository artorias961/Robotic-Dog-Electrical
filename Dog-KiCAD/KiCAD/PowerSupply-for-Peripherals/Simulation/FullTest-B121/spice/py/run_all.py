"""Run the case list, at most 3 processes, write decks/results.csv. usage: run_all.py [prefix]"""
import subprocess,sys,json,csv,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).resolve().parent;D=H.parent/'decks'
W='tov=14u ovr=1.224 tft=4.5u cl=0';C=[]
def a(d,label,*p):C.append((d,label,' '.join(p)))
o='01_input_step_ov'
a(o,'30 V in 5 us, typical U4');a(o,'33 V in 5 us, typical U4','vstep=33')
for v in(30,33):
    for t in('1u','5u','20u','50u','100u','200u','500u'):a(o,f'{v} V in {t}s, slowest U4, linear limiter ignored',f'vstep={v} trise={t} vbr1=31.9 kc=0.5',W)
a(o,'33 V, stiff source, slowest U4','vstep=33 ls=0.2u rs=10m vbr1=31.9 kc=0.5',W)
a(o,'30 V, U4 limiting removed','cl=0 ft=0');a(o,'33 V, U4 limiting removed','vstep=33 cl=0 ft=0')
a(o,'33 V, U4 limiting removed, slow OVP, low C','vstep=33 kc=0.5 vbr1=31.9 tov=14u ovr=1.224 cl=0 ft=0')
a(o,'33 V in 5 us, R4 = 215k, slowest U4','r4=215k vstep=33 vbr1=31.9 kc=0.5',W);a(o,'33 V in 200 us, R4 = 215k, slowest U4','r4=215k vstep=33 trise=200u vbr1=31.9 kc=0.5',W)
o='02_input_slow_ov';a(o,'typical threshold');a(o,'highest threshold, 1 ms rise','trise=1m tov=14u ovr=1.224');a(o,'R4 = 215k','r4=215k');a(o,'R4 = 215k, highest threshold, 1 ms rise','r4=215k trise=1m tov=14u ovr=1.224')
o='03_hot_plug'
for l in('0.5u','1u','2u','3u','4u'):
    a(o,f'{l}H cable, damper fitted',f'ls={l}',f'vbr1=31.9');a(o,f'{l}H cable, no damper',f'ls={l} damp=1e6 vbr1=31.9')
a(o,'4uH, no damper, no D1','ls=4u damp=1e6 vbr1=200')
a(o,'2uH, R4 = 215k','ls=2u vbr1=31.9 r4=215k');a(o,'4uH, R4 = 215k','ls=4u vbr1=31.9 r4=215k');a(o,'1uH, FIX 47 nF + R1 2.2k','ls=1u r1=2200 cgx=47n')
o='04_surge_61000_4_5';a(o,'500 V 2 ohm');a(o,'500 V 12 ohm','rgen=12')
o='05_reverse_discharged'
for v in(-1,-2,-3):a(o,f'-24 V live plug, Q1 threshold {v} V',f'vtq={v}')
a(o,'-30 V stiff, threshold -1 V','vin=30 rs=20m ls=0.5u vtq=-1')
f='r1=2200 cgx=47n'
a(o,'-24 V, threshold -1 V, FIX 47 nF + R1 2.2k','vtq=-1',f);a(o,'-30 V stiff, threshold -1 V, FIX 47 nF + R1 2.2k','vin=30 rs=20m ls=0.5u vtq=-1',f);a(o,'-24 V in 20 us, threshold -1 V','trv=20u vtq=-1');a(o,'-24 V, threshold -1 V, FIX 47 nF only','vtq=-1 cgx=47n');a(o,'-24 V, threshold -1 V, only D1 unidirectional','vtq=-1 uni=1')
o='06_reverse_charged';a(o,'-24 V on a charged board');a(o,'-24 V, 4 uH','ls=4u');a(o,'-24 V, FIX 47 nF + R1 2.2k',f);a(o,'-24 V, 47 nF only','cgx=47n');a(o,'input shorted, 1 uH','vin=0');a(o,'input shorted, FIX 47 nF + R1 2.2k','vin=0',f);a(o,'-24 V, bus at 10 V','vpre0=10 vbus0=10');a(o,'-24 V, bus at 5 V','vpre0=5 vbus0=5')
o='07_u4_inrush';a(o,'light load');a(o,'full 68 W present from 9 V','p1=30 p2=26 p3=12')
o='08_fan_rail_soft_start'
a(o,'five fans, 1 A stall each');a(o,'five fans, 2 A stall each','ipk=2');a(o,'five fans, 2 A stall, U15 at its minimum','ipk=2 ilj2=5.17');a(o,'five fans 0.2 A, 0.5 A stall','ipk=0.5 irun=0.2');a(o,'five fans, 1 A stall, U15 minimum','ilj2=5.17')
o='09_j3_start';a(o,'5 A resistive from the start');a(o,'0.7 A','rload=7.3');a(o,'overload 6.5 A at 5 V','rload=0.77')
o='10_j3_dead_short';a(o,'at the pins');a(o,'end of 30 cm 14 AWG','rsh=7m lsh=0.35u');a(o,'esr 10 mohm at pins','esr3=10m')
o='11_j8_dead_short';a(o,'at the pins');a(o,'end of 30 cm 14 AWG','rsh=7m lsh=0.35u')
o='12_fan_port_short'
a(o,'port pins, new fuse');a(o,'port pins, low board impedance','lbrd=12n rbrd=4m ll=5n rl=2m esrp=8m');a(o,'port pins, fuse at 250 mohm','rptc=250m');a(o,'end of 30 cm 26 AWG lead','rl=80m ll=0.35u');a(o,'end of 40 cm 28 AWG lead','rl=170m ll=0.45u')
o='13_breaker_open_kick';a(o,'8.5 A each');a(o,'11 A each','i12=11 i5=11 i33=11')
o='14_u2_high_side_short';a(o,'U2 fails, 1 A load');a(o,'U2 fails, low V5 capacitance','kv=0.5 iload=0.1')
o='14b_u3_high_side_short';a(o,'U3 fails, 1 A load');a(o,'U3 fails, 0.1 A load, low C','kv=0.7 iload=0.1')
o='15_power_down_reverse';a(o,'J3 empty');a(o,'J3 0.7 A','rload=7');a(o,'J3 empty, Schottky added','ds=1')
o='16_inductive_and_backdrive';a(o,'1 mH 5 A, fans 0.5 A at 14 V');a(o,'5 mH 5 A, fans 1 A at 18 V','lload=5m ibd=1 vbd=18')
o='17_short_then_overshoot'
a(o,'J8 short, 3 A load, typical');a(o,'J8 short, 0.5 A load','iload=0.5');a(o,'J8 short, 3 A, high valley limit, 80 % C','ival=8.6 kv=0.8');a(o,'same, C58 = 4.7 nF','ival=8.6 kv=0.8 cflt=4.7n')
five='vset=5.1 lx=3.3u rtop=12400 cbk=3.2m cbc=200u ilm=5.97';a(o,'J3 short, 5 A load, typical',five,'iload=5 kv=0.9');a(o,'J3 short, 5 A, high valley limit, 75 % C',five,'iload=5 ival=8.6 kv=0.75');a(o,'same, C57 = 4.7 nF',five,'iload=5 ival=8.6 kv=0.75 cflt=4.7n')
if __name__=='__main__':
    pre=sys.argv[1] if len(sys.argv)>1 else '';L=[c for c in C if c[0].startswith(pre)]
    def go(c):
        t=time.time()
        try:p=subprocess.run([sys.executable,str(H/'run.py'),str(D/(c[0]+'.cir')),*c[2].split()],capture_output=True,text=True,timeout=100);r=json.loads(p.stdout.splitlines()[0])
        except subprocess.TimeoutExpired:r={'res':{},'bad':['TIMEOUT 100 s, no result']}
        except Exception as e:r={'res':{},'bad':['RUN FAILED '+repr(e)[:80]]}
        return c,r,time.time()-t
    rows=[]
    with ThreadPoolExecutor(3) as ex:
        for c,r,t in ex.map(go,L):
            r.setdefault('res',{});r.setdefault('bad',[r.get('error','')])
            bad=[b for b in r['bad'] if 'out of interval' not in b]
            print(c[0][:22],'|',c[1],'|',{k:float('%.4g'%v) for k,v in r['res'].items()},'|',bad[:2],flush=True)
            for k,v in r['res'].items():rows.append([c[0],c[1],c[2],k,'%.5g'%v])
            for b in bad:rows.append([c[0],c[1],c[2],'NOT MEASURED',b.strip()[:100]])
    if not pre:
        with open(D/'results.csv','w',newline='') as f:w=csv.writer(f);w.writerow(['deck','case','parameters changed','quantity','value (V, A, s, J, A2s, W, or us where named)']);w.writerows(rows)

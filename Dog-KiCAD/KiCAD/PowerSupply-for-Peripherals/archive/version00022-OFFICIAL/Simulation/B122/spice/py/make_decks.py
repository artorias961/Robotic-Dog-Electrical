"""Build every deck in ../decks from board.txt values. No design file is changed."""
from pathlib import Path
from lib import R,C,P,net
from sub import *
D=Path(__file__).resolve().parents[1]/'decks';D.mkdir(exist_ok=True)
n=lambda x:'%.6g'%x
METH=lambda k:'trap' if k[:2] in('03','05') else 'gear'
def save(name,title,note,body,meas,tran,params,extra=''):
    s=['* '+title]+['* '+x for x in note.strip().splitlines()]+['* Component values: board.txt (B1.22). Run in KiCad ngspice: source this file, results print as name = value.']
    s+=['.param %s=%s%s'%(k,v,('   ; '+c) if c else '') for k,v,c in params]
    s+=[body.strip(),f'.options method={METH(name)} reltol=2e-3 abstol=1e-7 vntol=1e-5 itl4=200 itl1=500 gmin=1e-10','.tran '+tran+' uic','.control','run']+meas.strip().splitlines()+([extra] if extra else [])
    s+=['.endc','.end'];(D/(name+'.cir')).write_text('\n'.join(x for x in s if x)+'\n')
RD=R('R88');ILIM4=18/(R('R6')/1e3)
assert net('Q1',2)=='/FUSED' and net('Q1',3)=='/PRE24' and net('D5',1)=='/PRE24' and net('D5',2)=='/GATE' and net('F1',2)=='/FUSED'
DAMP='\n'.join(f'{a} pre {b} {n(R(a))}\n{c} {b} 0 {{{n(C(c))}*kc}} ic={{vpre0}}' for a,b,c in(('R88','d1','C97'),('R89','d2','C98'),('R90','d3','C99')))
def front(damp=True):
    return f'''RF1 raw fused 9m
* F1 0451007.MRL: 9 mohm, 10.32 A2s melting (Littelfuse)
XQ1 gate fused pre SUM110P06
R1 gate 0 {{r1}}
D5 gate pre Z12
* cgx is C159, new on B1.22. uni is an option that is NOT on the board: D1 replaced by unidirectional SMCJ26A
Cgx gate pre {{cgx}}
Buni 0 pre I={{uni}}*max(0,(-V(pre)-0.8)/0.015)
C42 pre 0 {{{n(C('C42'))}*0.6}} ic={{vpre0}}
{DAMP if damp else ''}
VD1 pre pd1 0
XD1 pd1 0 SMCJ26CA vbr={{vbr1}}
Bvgs vgsq 0 V=v(gate)-v(pre)
Rvgs vgsq 0 1meg
Bvds vdsq 0 V=v(pre)-v(fused)
Rvds vdsq 0 1meg
RAUX pre aux {n(R('R43'))}
DAUX 0 aux Z12
R2 pre uv {n(R('R2'))}
R3 uv 0 {n(R('R3'))}
R4 pre ov {{r4}}
R5 ov 0 {n(R('R5'))}
C44 slew 0 {n(C('C44'))} ic={{vsl0}}
R7 bus pgth {n(R('R7'))}
R8 pgth 0 {n(R('R8'))}
Vshdn shdn 0 2.5
Rpg pg 0 1meg'''
cb=[r for r in P if r[0]=='C' and r[1:].isdigit() and net(r,1)=='/BUS24' and P[r]['val'].startswith('10u')]
def bank(v):
    c=[r for r in P if r[0]=='C' and net(r,1)=='/'+v]
    return len([r for r in c if P[r]['val'].startswith('10u')]),len([r for r in c if P[r]['val'].startswith('4u7')])
BUS=f'''* BUS24: {len(cb)} x 10 uF 50 V X7R 1210, kc = share left at 24 V bias (ASSUMED 0.6, Murata curve not read)
CB bus eb {{{len(cb)}*10u*kc}} ic={{vbus0}}
REB eb 0 1m
VD22 0 d22 0
DD22 d22 bus SS54
'''
for v,f,rf in(('VIN1','F9',16e-3),('VIN2','F10',36.7e-3),('VIN3','F11',78e-3)):
    a,b=bank(v);BUS+=f'''R{f} bus {v.lower()} {n(rf+4e-3)}
C{v}c {v.lower()} 0 {{{a}*10u*kc}} ic={{vbus0}}
C{v}t {v.lower()} e{v.lower()} {n(b*4.7e-6)} ic={{vbus0}}
R{v}t e{v.lower()} 0 {n(.3/b)}
B{v} {v.lower()} 0 I={{p{v[-1]}}}/max(V({v.lower()}),8)*min(1,max(0,(V({v.lower()})-4)/2))
'''
loads=[('p1','15','W drawn by U1 (12 V)'),('p2','5','W drawn by U2 (5 V)'),('p3','2.5','W drawn by U3 (3.3 V)')]
kc=('kc','0.6','ceramic capacitance left at bias, ASSUMED')
U4x=f'XU4 pre bus uv ov slew pgth pg shdn TPS26630 iol={{iol}} uvr=1.2 uvf=1.122 ovr={{ovr}} ovf=1.122 tov={{tov}} tft={{tft}} tcl={{tcl}} cl_en={{cl}} ft_en={{ft}} ton0={{ton0}}'
u4p=[('iol',n(ILIM4),f'18/R6 with R6 = {n(R("R6"))}'),('ovr','1.2','OVP threshold 1.176-1.224'),('tov','11u','OVP delay 8.5-14 us'),('tft','3.2u','fast trip delay 2.2-4.5 us'),('tcl','50u','time for linear limiter, ASSUMED'),('cl','1','1 = linear limiter present'),('ft','1','1 = fast trip present'),('r4',n(R('R4')),'R4, board value'),('vtq','-2','Q1 threshold, data sheet -1 to -3'),('r1',n(R('R1')),'R1, board value'),('cgx',n(C('C159')),'C159 gate-source capacitor, board value. B1.21 had none (1p)'),('uni','0','1 = proposed unidirectional D1'),('trv','100n','rise time of the reversed input (deck 05 only)')]
SUB=U4+Q1+D1+SS54+Z12
# 01 fast input step
save('01_input_step_ov','Fast input overvoltage step into a running board, peak on BUS24',
'''Source steps from 24 V to vstep in trise behind rs and ls. U4 opens on OVP after tov.
Checks the earlier estimate of 31 V (30 V step) and 34 V (33 V step) on BUS24.
Set cl=0 ft=0 to remove U4 current limiting: this reproduces the assumption behind that estimate.
Limits: TPS56637 VIN 28 V recommended, 32 V absolute. U4 IN 67 V.''',
f'''Vsrc src 0 PWL(0 24 200u 24 {{200u+trise}} {{vstep}})
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS}{SUB}''',
'''meas tran bus_before find v(bus) at=195u
meas tran bus_peak max v(bus) from=200u to=600u
meas tran vin1_peak max v(vin1) from=200u to=600u
meas tran vin2_peak max v(vin2) from=200u to=600u
meas tran pre_peak max v(pre) from=200u to=600u
meas tran i_u4_peak max i(v.xu4.vs) from=200u to=600u
meas tran i_d1_peak max i(vd1) from=200u to=600u''','50n 700u 0 50n',
[('vstep','30','V'),('trise','5u',''),('ls','1u','H'),('rs','50m','ohm'),('vbr1','30.4','D1 breakdown 28.9-31.9'),('vpre0','24',''),('vbus0','24',''),('vsl0','4.17',''),('ton0','1',''),kc]+loads+u4p)
# 02 slow ramp through OVP
save('02_input_slow_ov','Slow input rise through the OVP threshold, highest steady BUS24',
'''Input rises from 24 V to vstep in trise. Shows the highest BUS24 with the worst threshold, and the release point on the way down.''',
f'''Vsrc src 0 PWL(0 24 1m 24 {{1m+trise}} {{vstep}} {{2m+trise}} {{vstep}} {{2m+2*trise}} 22)
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS}{SUB}''',
'''meas tran bus_peak max v(bus)
meas tran pre_at_trip when v(bus)=22 fall=1
meas tran pre_trip find v(pre) when v(xu4.ovq)=0.5 rise=1
meas tran pre_release find v(pre) when v(xu4.ovq)=0.5 fall=1''','2u {4m+2*trise} 0 2u',
[('vstep','28','V'),('trise','10m',''),('ls','1u','H'),('rs','50m','ohm'),('vbr1','30.4',''),('vpre0','24',''),('vbus0','24',''),('vsl0','4.17',''),('ton0','1',''),kc]+loads+u4p)
# 03 hot plug
save('03_hot_plug','Live 24 V plugged into a discharged board, peak at PRE24 and current through F1',
'''Contact closes in 100 ns behind ls and rs. damp=1 keeps R88-R90 and C97-C99, damp=1e6 removes them (multiplies R88-R90).
U4 is off during the event (UVLO delay). D1 included. Set vbr1=200 to remove D1.''',
f'''Vsrc src 0 PWL(0 0 1u 0 1.1u {{vin}})
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front().replace(f'R88 pre d1 {n(RD)}',f'R88 pre d1 {{{n(RD)}*damp}}').replace(f'R89 pre d2 {n(RD)}',f'R89 pre d2 {{{n(RD)}*damp}}').replace(f'R90 pre d3 {n(RD)}',f'R90 pre d3 {{{n(RD)}*damp}}')}
{U4x}
{BUS}{SUB}
Bp88 pp88 0 V=(V(pre)-V(d1))^2/({n(RD)}*damp)
Rp88 pp88 0 1meg
Bi2t 0 i2t I=i(Ls)*i(Ls)*1u
Ci2t i2t 0 1u ic=0
Be88 0 e88 I=V(pp88)*1u
Ce88 e88 0 1u ic=0
Btov 0 tov I=v(pre)>25.2 ? 1 : 0
Ctov tov 0 1u ic=0''',
'''meas tran pre_peak max v(pre)
meas tran i_f1_peak max i(ls)
meas tran i2t_f1 max v(i2t)
meas tran p_r88_peak max v(pp88)
meas tran e_r88_J max v(e88)
meas tran i_d1_peak max i(vd1)
meas tran vgs_min min v(vgsq)
meas tran us_above_25V2 max v(tov)
meas tran ovp_tripped max v(xu4.ovq)
meas tran ovp_at_end find v(xu4.ovq) at=590u
meas tran pre_min_after min v(pre) from=30u to=590u''','20n 600u 0 20n',
[('vin','24','V'),('ls','1u','H'),('rs','50m','ohm'),('damp','1',''),('vbr1','28.9','D1 breakdown, low end clamps first; 31.9 gives the highest peak'),('vpre0','0',''),('vbus0','0',''),('vsl0','0',''),('ton0','0',''),kc]+loads+u4p)
# 04 surge
save('04_surge_61000_4_5','IEC 61000-4-5 style 1.2/50 us, 500 V, 2 ohm pulse into J1. INFORMATION ONLY',
'''Generator: 1.2/50 us double exponential open voltage behind 2 ohm on top of 24 V, no decoupling network. D1 straight line from the 10/1000 point, which
overstates the clamp voltage for an 8/20 us current. TVS energy is compared with 1500 W 10/1000 (about 1.5 J).''',
f'''Bsur src 0 V=24+(time>10u ? {{vsur}}*1.037*(exp(-(time-10u)/68.2u)-exp(-(time-10u)/0.405u)) : 0)
Rs src s1 {{rgen}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS}{SUB}
Be1 0 e1 I=v(pre)*i(vd1)*1u
Ce1 e1 0 1u ic=0
Bi2t 0 i2t I=i(Ls)*i(Ls)*1u
Ci2t i2t 0 1u ic=0''',
'''meas tran pre_peak max v(pre)
meas tran bus_peak max v(bus)
meas tran i_gen_peak max i(ls)
meas tran i_d1_peak max i(vd1) from=9u to=400u
meas tran i_u4_peak max i(v.xu4.vs) from=9u to=400u
meas tran e_d1_J max v(e1)
meas tran i2t_f1 max v(i2t)''','20n 400u 0 20n',
[('vsur','500','V'),('rgen','2','ohm'),('ls','0.5u','H'),('vbr1','30.4',''),('vpre0','24',''),('vbus0','24',''),('vsl0','4.17',''),('ton0','1',''),kc]+loads+u4p)
# 05 reverse discharged
save('05_reverse_discharged','Reversed input on a discharged board: Q1 stress',
'''-vin applied in 100 ns behind ls. FUSED has only the MOSFET capacitance, so it can ring to about twice the input.
Limits: Q1 VDS 60 V, VGS 20 V, avalanche 281 mJ. U4 IN -0.3 V.''',
f'''Vsrc src 0 PWL(0 0 1u 0 {{1u+trv}} {{-vin}})
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS}{SUB}
Bneg 0 tneg I=v(pre)<-0.3 ? 1 : 0
Cneg tneg 0 1u ic=0''',
'''meas tran fused_min min v(fused)
meas tran vds_worst max v(vdsq)
meas tran vgs_min min v(vgsq)
meas tran vgs_max max v(vgsq)
meas tran pre_min min v(pre)
meas tran us_pre_below_0V3 max v(tneg)
meas tran i_min min i(ls)
meas tran i_u4_reverse min i(v.xu4.vs)
meas tran i_d22_peak max i(vd22)
meas tran i_end find i(ls) at=195u''','4n 200u 0 4n',
[('vin','24','V'),('ls','1u','H'),('rs','50m','ohm'),('vbr1','30.4',''),('vpre0','0',''),('vbus0','0',''),('vsl0','0',''),('ton0','0',''),kc]+loads+u4p)
# 06 reverse charged
save('06_reverse_charged','Reversed input while BUS24 is still charged. Also input short (vin=0)',
'''Board was running, the plug is pulled and a reversed supply is connected before the capacitors discharge.
Q1 gate is still 12 V below PRE24, so Q1 is ON. U4 has IN tied to IN_SYS with no blocking FET, so it does not block either.
Limits: U4 IN -0.3 V, Q1 pulsed 240 A, D22 5 A average. r1 is the gate resistor (board 4.7k).''',
f'''Vsrc src 0 PWL(0 {{vbus0}} 600u {{vbus0}} 600.1u {{-vin}})
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS}{SUB}
Bi2t 0 i2t I=time>599u ? i(Ls)*i(Ls)*1u : 0
Ci2t i2t 0 1u ic=0
Bneg 0 tneg I=v(pre)<-0.3 ? 1 : 0
Cneg tneg 0 1u ic=0''',
'''meas tran i_f1_reverse min i(ls) from=600u to=1.4m
meas tran i_u4_reverse min i(v.xu4.vs) from=600u to=1.4m
meas tran i2t_f1 max v(i2t)
meas tran pre_min min v(pre) from=600u to=1.4m
meas tran bus_min min v(bus) from=600u to=1.4m
meas tran us_pre_below_0V3 max v(tneg)
meas tran i_d22_peak max i(vd22) from=600u to=1.4m
meas tran vds_worst max v(vdsq) from=600u to=1.4m
meas tran t_q1_off when v(vgsq)=-2 rise=1 td=600u
meas tran i_end find i(ls) at=1.38m''','20n 1.4m 0 20n',
[('vin','24','V'),('ls','1u','H'),('rs','50m','ohm'),('vbr1','30.4',''),('vpre0','24',''),('vbus0','24',''),('vsl0','4.17',''),('ton0','1',''),kc]+loads+u4p)
# 07 U4 inrush
save('07_u4_inrush','U4 dVdt start into the real BUS24 capacitance',
'''24 V already present, UVLO passes, U4 waits 5.7 ms, then ramps at 2 uA x 25 / C44. Loads start when BUS24 passes 9 V.
Energy in U4 is compared with the thermal limit loop (145 C).''',
f'''Vsrc src 0 PWL(0 0 1m 0 {{1m+tin}} 24)
Rs src s1 {{rs}}
Ls s1 raw {{ls}} ic=0
{front()}
{U4x}
{BUS.replace(')-4)/2)',')-9)/2)')}{SUB}
Be 0 e4 I=(v(pre)-v(bus))*i(v.xu4.vs)*1u
Ce e4 0 1u ic=0''',
'''meas tran i_inrush_noload max i(v.xu4.vs) from=8m to=20m
meas tran i_peak max i(v.xu4.vs) from=8m to=80m
meas tran t10 when v(bus)=2.4 rise=1
meas tran t90 when v(bus)=21.6 rise=1
meas tran e_u4_J max v(e4)
meas tran pg_high when v(xu4.pgo)=0.98 rise=1''','5u 90m 0 5u',
[('tin','1m','input rise time'),('ls','1u','H'),('rs','50m','ohm'),('vbr1','30.4',''),('vpre0','0',''),('vbus0','0',''),('vsl0','0',''),('ton0','0',''),kc]+[('p1','30',''),('p2','26',''),('p3','12','')]+u4p)
s7=(D/'07_u4_inrush.cir').read_text()
import re
for k,v in(('p1','2'),('p2','2'),('p3','1')):s7=re.sub(r'(?m)^\.param %s=\S+.*$'%k,f'.param {k}={v}   ; W, light because U5-U7, U12, U15, U17 connect the real loads later. Try 30, 26, 12 to see U4 stall',s7)
(D/'07_u4_inrush.cir').write_text(s7)
IL=lambda r:3334/R(r)               # TPS25947 eq: 3334/RILM
IA=lambda r:1460/R(r)+0.11          # TPS25983 eq 5
par=lambda *r:1/sum(1/R(x) for x in r)
def conv(rail,vset,ilim):
    return f'''* {rail}: averaged TPS56637 stage, regulates to {vset} V, average current limit {ilim} A (valley limit 7.5 A typ + half ripple). ASSUMED 8 mohm droop
Bsrc 0 {rail.lower()} I=max(-2,min({ilim},({vset}-V({rail.lower()}))/8m))
'''
def cer(net_,num,unit,share,esr,node,ic='0'):
    return f'C{node} {net_} {node} {{{num}*{unit}*{share}}} ic={{{ic}}}\nR{node} {node} 0 {esr}\n'
# 08 Q5 soft ramp with fans
OUT2=f'''* OUT2 bank: C126-C128 with R111-R113, C123/C124 22 uF at 12 V bias (ASSUMED 0.6 left), 0.4 uF small parts
'''+''.join(f'{r} o2 st{i} {n(R(r))}\n{c} st{i} se{i} {n(C(c))} ic={{vo20}}\nRse{i} se{i} 0 {{esrp}}\n' for i,(r,c) in enumerate((('R111','C126'),('R112','C127'),('R113','C128'))))+f'''Co2c o2 oc2 {{2*{n(C('C123'))}*0.6}} ic={{vo20}}
Roc2 oc2 0 2m
R107 o2 0 {n(R('R107'))}
Rlt o2 0 3k
XD9 o2 0 SMAJ13A
'''
GATE=f'''R95 vin1 gate12 {n(R('R95'))}
R96 gate12 0 {n(R('R96'))}
R110 gate12 slew12 {n(R('R110'))}
C109 slew12 0 {n(C('C109')+C('C110'))} ic={{vg0}}
D39 ramp12 gate12 Z12
XQ5 gate12 start12 ramp12 AOD4184
L9 ramp12 o2 1u ic=0
D35 0 ramp12 SS54
Cst start12 0 {n(C('C80')+C('C125'))} ic={{vo20}}
Rpre start12 o2 {n(par('R98','R99','R100'))}
* U22 + J2PG + Q6/Q7: hold the gate low until OUT2 has moved and START12 is up
Bj2 j2t 0 V=V(o2)*{n(R('R104')/(R('R103')+R('R104')))}>V(start12)*{n(R('R102')/(R('R101')+R('R102')))} ? V(start12)*{n(R('R92')/(R('R91')+R('R92')))} : 0
Rj2 j2t j2pg 7.7k
Cj2 j2pg 0 200p ic={{2.8*vo20/12}}
Bq7 gate12 0 I=V(j2pg)<1.05 ? V(gate12)/{n(R('R97'))} : 0
'''
T13=TVS('SMAJ13A (D9, D28)','SMAJ13A',(14.4,15.9),21.5,18.6);T6=TVS('SMAJ6.0A (D13, D29)','SMAJ6',(6.67,7.37),10.3,38.8).replace('DF ','DF6 ').replace(' DF\n',' DF6\n');T5=TVS('SMAJ5.0A (D30)','SMAJ5',(6.4,7.0),9.2,43.5).replace('DF ','DF5 ').replace(' DF\n',' DF5\n')
E15=f'XU15 seq12 start12 ready1 dv15 TPS259830L ilim={{ilj2}} ton0={{on0}} v0={{vo20}}\nC78 dv15 0 {n(C("C78"))} ic={{(vo20+5)*on0}}\n'
save('08_fan_rail_soft_start','12 V fan rail start: U15, short check, Q5 ramp, OUT2 bank, five fans starting together',
'''Each fan is a stalled-motor load that falls from ipk to irun (both at 12 V) with time constant tspin, proportional to voltage.
Limits: Q5 40 V, junction rise bound = 3 C/W (junction to case max) x peak power. U15 limit 5.97 A (5.2 to 6.7 with tolerance).
DELAY arms the J2 latch about 0.36 s after PG24. This deck shows whether OUT2 is above 10.45 V before that.
The AOD4184A SOA curve is a picture in the data sheet and was not digitised.''',
f'''Vin1 vin1 0 24
Vp12 p12s 0 PWL(0 12.06 1 12.06)
Rp12 p12s seq12 30m
Cseq seq12 0 11u ic=12.06
Vr1 ready1 0 PWL(0 0 1m 0 1.1m 2.5)
{E15}{GATE}{OUT2}Btau spin 0 V=1
Rspin spin 0 1meg
* spin-up state: 0 at rest, 1 at speed, moves only while the fans have voltage
Bsp 0 w I=1u*(V(o2)/12-V(w))/{{tspin}}
Csp w 0 1u ic=0
Bfan o2 0 I={{nf}}*max(0,V(o2))/12*({{ipk}}+({{irun}}-{{ipk}})*min(1,V(w)))*min(1,max(0,(V(o2)-3)/2))
Bpq pq 0 V=(V(start12)-V(ramp12))*i(v.xu15.vs)
Rpq pq 0 1meg
Beq 0 eq5 I=V(pq)*1u
Ceq eq5 0 1u ic=0
{U12}{Q5}{SS54}{Z12}{T13}''',
'''meas tran i_u15_peak max i(v.xu15.vs)
meas tran p_q5_peak max v(pq)
meas tran e_q5_J max v(eq5)
meas tran start12_min min v(start12) from=40m to=600m
meas tran t_out2_1V when v(o2)=1 rise=1
meas tran t_out2_ok when v(o2)=10.9 rise=1
meas tran out2_end find v(o2) at=590m''','20u 600m 0 20u',
[('nf','5','fans'),('ipk','1','A per fan while stalled at 12 V'),('irun','0.5','A per fan running'),('tspin','0.3','s'),('ilj2',n(IA('R78')),f'1460/R78+0.11, R78 = {n(R("R78"))}'),('esrp','12m','ESR of C126-C128, ASSUMED'),('on0','0',''),('vo20','0',''),('vg0','0','')])
# 09 P5 chain start
save('09_j3_start','5 V chain start: U2, U6, U11, U12 into C111-C114 and C129-C130 with a load on J3',
'''U6 ramps with C50, U11 follows PG2, READY2 enables U12, U12 ramps with C61. Peak current is compared with the 3.5 A breaker per device.
rload is connected from the start (0.85 ohm = 6 A at 5.1 V, 1.02 = 5 A).''',
f'''Bset set 0 V=5.1*min(1,time/2m)
Rset set 0 1meg
Bsrc 0 v5 I=max(-2,min(8.4,(V(set)-V(v5))/8m))
Cv5 v5 0 {{88u*0.9}} ic=0
XD29 v5 0 SMAJ6
R21 v5 en2 {n(R('R21'))}
R22 en2 0 {n(R('R22'))}
R23 v5 ov2 {n(R('R23'))}
R24 ov2 0 {n(R('R24'))}
R25 p5 th2 {n(R('R25'))}
R26 th2 0 {n(R('R26'))}
C50 dv2 0 {n(C('C50'))} ic=0
Cd11 dv11 0 1p ic=0
XU6 v5 p5 en2 ov2 th2 pg2 dv2 TPS259474L ilim={n(IL('R27'))}
XU11 v5 p5 pg2 ov2 th2 rdy2 dv11 TPS259474L ilim={n(IL('R61'))}
R30 p5 pg2 {n(R('R30'))}
R31 pg2 0 {n(R('R31'))}
R62 pg2 rdy2 {n(R('R62'))}
C49 p5 0 {{{n(C('C49')+C('C62'))}*0.9}} ic=0
R28 p5 0 500
D24 0 p5 SS54
XU12 p5 o3 rdy2 dvpc TPS259830L ilim={{ilj3}}
C61 dvpc 0 {n(C('C61'))} ic=0
Co3c o3 oc3 {{400u*0.5}} ic=0
Roc3 oc3 0 1m
Co3p o3 op3 {n(C('C129')+C('C130'))} ic=0
Rop3 op3 0 5m
XD13 o3 0 SMAJ6
Rload o3 0 {{rload}}
{U5}{U12}{SS54}{T6}''',
'''meas tran i_u12_peak max i(v.xu12.vs)
meas tran i_u6_peak max i(v.xu6.vs)
meas tran i_u11_peak max i(v.xu11.vs)
meas tran t_j3_ok when v(o3)=4.75 rise=1
meas tran j3_end find v(o3) at=195m
meas tran lat6 max v(xu6.lat)''','10u 200m 0 10u',
[('rload','1.02','ohm'),('ilj3',n(IA('R63')),f'1460/R63+0.11, R63 = {n(R("R63"))}')])
# 10 J3 short
save('10_j3_dead_short','Dead short at J3 with 5 V running',
'''rsh and lsh: total short path outside the board copper. 1 mohm 20 nH = short at the pins, 10 mohm 0.5 uH = end of a 30 cm 14 AWG lead.
The bank discharges locally. U12 fast trip is fixed at 86.4 A while PG is high, so U6/U11 (22.2 A or 2 x limit) may act first and latch the rail.''',
f'''Bsrc 0 v5 I=max(-2,min(8.4,(5.1-V(v5))/8m))
Cv5 v5 0 {{88u*0.9}} ic=5.1
XU6 v5 p5 v5x 0 v5x pg2 dv2 TPS259474L ilim={n(IL('R27'))} ton0=1 v0=5.1
XU11 v5 p5 v5x 0 v5x pg2b dv11 TPS259474L ilim={n(IL('R61'))} ton0=1 v0=5.1
Vx v5x 0 2
C50 dv2 0 {n(C('C50'))} ic=10
Cd11 dv11 0 1p ic=10
Rpg pg2 v5x 10k
Rpgb pg2b v5x 10k
C49 p5 0 {{{n(C('C49')+C('C62'))}*0.9}} ic=5.1
D24 0 p5 SS54
XU12 p5 o3 v5x dvpc TPS259830L ilim={{ilj3}} ton0=1 v0=5.1
C61 dvpc 0 {n(C('C61'))} ic=10
Co3c o3 oc3 {{400u*0.5}} ic=5.05
Loc3 oc3 oc3r 1n
Roc3 oc3r 0 1m
Co3p o3 op3 {n(C('C129')+C('C130'))} ic=5.05
Lop3 op3 op3r 3n
Rop3 op3r 0 {{esr3}}
XD13 o3 0 SMAJ6
Lsh o3 ls1 {{lsh}} ic=0
Rsh ls1 ls2 {{rsh+2m}}
Bsw ls2 0 I=V(ls2)*(1m+2000*0.5*(1+tanh((time-20u)/50n)))
Bi2t 0 i2t I=i(Lsh)*i(Lsh)*1u
Ci2t i2t 0 1u ic=0
{U5}{U12}{SS54}{T6}''',
'''meas tran i_short_peak max i(lsh)
meas tran i2t_short max v(i2t)
meas tran i_u12_peak max i(v.xu12.vs)
meas tran i_u6_peak max i(v.xu6.vs)
meas tran v5_min min v(v5)
meas tran v5_max max v(v5)
meas tran j3_min min v(o3)
meas tran u6_latched max v(xu6.lat)''','50n 2m 0 50n',
[('rsh','1m','ohm'),('lsh','20n','H'),('esr3','5m','two polymer parts in parallel, ASSUMED'),('ilj3',n(IA('R63')),'')])
# 11 J8 short
save('11_j8_dead_short','Dead short at J8 with 3.3 V running','''Same circuit as deck 10 with the 3.3 V parts: U7, U16, U17, C115-C119, C131-C133.''',
f'''Bsrc 0 v33 I=max(-2,min(8.4,(3.384-V(v33))/8m))
Cv33 v33 0 {{88u*0.95}} ic=3.384
XU7 v33 p33 vx 0 vx pg3 dv3 TPS259474L ilim={n(IL('R38'))} ton0=1 v0=3.384
XU16 v33 p33 vx 0 vx pg3b dv16 TPS259474L ilim={n(IL('R80'))} ton0=1 v0=3.384
Vx vx 0 2
C53 dv3 0 {n(C('C53'))} ic=8.3
Cd16 dv16 0 1p ic=8.3
Rpg pg3 vx 10k
Rpgb pg3b vx 10k
C52 p33 0 {{{n(C('C52')+C('C91'))}*0.95}} ic=3.384
D25 0 p33 SS54
XU17 p33 o8 vx dv8 TPS259830L ilim={{ilj8}} ton0=1 v0=3.384
C90 dv8 0 {n(C('C90'))} ic=8.3
Co8c o8 oc8 {{500u*0.75}} ic=3.36
Loc8 oc8 oc8r 0.8n
Roc8 oc8r 0 1m
Co8p o8 op8 {n(C('C131')*3)} ic=3.36
Lop8 op8 op8r 3n
Rop8 op8r 0 {{esr8}}
Lsh o8 ls1 {{lsh}} ic=0
Rsh ls1 ls2 {{rsh+2m}}
Bsw ls2 0 I=V(ls2)*(1m+2000*0.5*(1+tanh((time-20u)/50n)))
Bi2t 0 i2t I=i(Lsh)*i(Lsh)*1u
Ci2t i2t 0 1u ic=0
{U5}{U12}{SS54}''',
'''meas tran i_short_peak max i(lsh)
meas tran i2t_short max v(i2t)
meas tran i_u17_peak max i(v.xu17.vs)
meas tran v33_min min v(v33)
meas tran j8_min min v(o8)
meas tran u7_latched max v(xu7.lat)''','50n 2m 0 50n',
[('rsh','1m','ohm'),('lsh','20n','H'),('esr8','3.5m','three polymer parts in parallel, ASSUMED'),('ilj8',n(IA('R82')),f'1460/R82+0.11, R82 = {n(R("R82"))}')])
# 12 fan port short
save('12_fan_port_short','Hard short on one fan port with the 12 V fan rail running',
'''rl, ll: fan lead. 4 mohm 10 nH = port pins shorted, 80 mohm 0.35 uH = end of a 30 cm 26 AWG lead. lbrd: board loop from C123/C124 to the port.
F21-F25 BSMD1206-110-16V: 40 mohm min, 250 mohm max, 100 A fault rating at 16 V. Fuse heating is not modelled, only its I2t and energy.''',
f'''Vin1 vin1 0 24
Bsrc 0 v12 I=max(-2,min(8.4,(12.06-V(v12))/8m))
Cv12 v12 0 {{88u*0.6}} ic=12.06
XU5 v12 p12 vx 0 vx pg1 dv1 TPS259474L ilim={n(IL('R16'))} ton0=1 v0=12.06
XU10 v12 p12 vx 0 vx pg1b dv10 TPS259474L ilim={n(IL('R59'))} ton0=1 v0=12.06
Vx vx 0 2
C47 dv1 0 {n(C('C47'))} ic=17
Cd10 dv10 0 1p ic=17
Rpg pg1 vx 10k
Rpgb pg1b vx 10k
C46 p12 0 {{{n(C('C46'))}*0.8}} ic=12.06
D23 0 p12 SS54
RF2 p12 seq12 12m
C79 seq12 0 0.7u ic=12.06
{E15.replace('ready1','vx')}{GATE}{OUT2.replace('Roc2 oc2 0 2m','Roc2 oc2 oc2r 2m'+chr(10)+'Loc2 oc2r 0 0.7n')}
F21eq o2 fa1 {{rptc}}
Lsh fa1 ls1 {{lbrd+ll}} ic=0
Rsh ls1 ls2 {{rbrd+rl}}
Bsw ls2 0 I=V(ls2)*(1m+2000*0.5*(1+tanh((time-20u)/50n)))
Bi2t 0 i2t I=i(Lsh)*i(Lsh)*1u
Ci2t i2t 0 1u ic=0
Bov100 0 t100 I=i(Lsh)>100 ? 1u : 0
Ct100 t100 0 1u ic=0
{U5}{U12}{Q5}{SS54}{Z12}{T13}'''.replace('F21eq','RF21'),
'''meas tran i_short_peak max i(lsh)
meas tran us_over_100A max v(t100)
meas tran i2t max v(i2t)
meas tran i_u15_peak max i(v.xu15.vs)
meas tran i_u5_peak max i(v.xu5.vs)
meas tran i_l9_peak max i(l9)
meas tran ramp12_min min v(ramp12)
meas tran start12_max max v(start12)
meas tran v12_max max v(v12)
meas tran o2_min min v(o2)
meas tran i_at_1ms find i(lsh) at=1m
meas tran i_at_4ms find i(lsh) at=4m
meas tran u5_latched max v(xu5.lat)''','50n 5m 0 50n',
[('rptc','40m','fuse resistance 40 to 250 mohm'),('rl','4m',''),('ll','10n',''),('lbrd','20n','board loop, ASSUMED from about 30 mm over the ground plane'),('rbrd','6m','board copper there and back, ASSUMED'),('esrp','12m','ESR of C126-C128, ASSUMED'),('ilj2',n(IA('R78')),''),('on0','1',''),('vo20','12.0',''),('vg0','21.0','')])
# 13 load dump
save('13_breaker_open_kick','U5-U7 open at their trip current: inductor energy lands on the raw rails',
'''Converter control stops the high side, so L1-L3 discharge into the raw ceramics only. i12, i5, i33 = inductor current when the breaker opens (both devices at max limit plus half ripple).
Limits: TPS25947 IN 28 V, capacitors 25 V, U8 backup trip 13.55 / 5.60 / 3.69 V. A trip there latches the whole board.''',
f'''L1 0 v12 6.8u ic={{i12}}
Cv12 v12 0 {{88u*0.6}} ic=12.06
XD28 v12 0 SMAJ13A
L2 0 v5 3.3u ic={{i5}}
Cv5 v5 0 {{88u*0.9}} ic=5.1
XD29 v5 0 SMAJ6
L3 0 v33 2.2u ic={{i33}}
Cv33 v33 0 {{88u*0.95}} ic=3.384
XD30 v33 0 SMAJ5
* S12, S5, S33 monitor nodes with C56-C58
R51 v12 s12 {n(R('R51'))}
R52 s12 0 {n(R('R52'))}
C56 s12 0 1n ic=2.22
R53 v5 s5 {n(R('R53'))}
R54 s5 0 {n(R('R54'))}
C57 s5 0 1n ic=2.27
R55 v33 s33 {n(R('R55'))}
R56 s33 0 {n(R('R56'))}
C58 s33 0 4.7n ic=2.29
{T13}{T6}{T5}''',
'''meas tran v12_peak max v(v12)
meas tran v5_peak max v(v5)
meas tran v33_peak max v(v33)
meas tran s12_peak max v(s12)
meas tran s5_peak max v(s5)
meas tran s33_peak max v(s33)''','20n 40u 0 20n',
[('i12','8.5','A'),('i5','8.5','A'),('i33','8.5','A')])
# 14 converter high side short
save('14_u2_high_side_short','U2 high-side switch fails short: 24 V reaches V5 through L2',
'''OVLO of U6/U11 opens J3 in about 1.2 us. U8 pulls OFF low (1 us comparator, LM339B) and U4 opens 1 us later. The BUS24 charge still flows through U2 and D29.
Limits: TPS25947 IN 28 V, V5 capacitors 25 V, J3 load maximum (Teensy VIN 5.5 V), F10 melting 0.53 A2s, D29 400 W 10/1000.''',
f'''Vsrc src 0 24
Rs src bus0 {{rs}}
* U4 as a switch with its shutdown delay and 5.8 A limit after the fast trip
Vs4 bus0 bs 0
Bu4 bs bus I=V(q4)>0.5 ? 0 : min(11.6,(V(bs)-V(bus))/31m)
Boff 0 ofd I=V(s5)>2.5 ? 1u/2u : -V(ofd)*0.2
Cofd ofd 0 1u ic=0
Bq4 0 q4 I=1m*((u(V(ofd)-1)+u(V(q4)-0.5)>0.5 ? 1 : 0)-V(q4))
Cq4 q4 0 0.2n ic=0
CB bus 0 {{80u*0.6+76u}} ic=24
RF10 bus vin2 45m
Cv2 vin2 0 {{20u*0.6}} ic=24
Cv2t vin2 e2 18.8u ic=24
Rv2t e2 0 75m
Bhs vin2 sw I=(V(vin2)-V(sw))/26m*0.5*(1+tanh((time-5u)/50n))
Dls 0 sw SS54
L2 sw v5 3.3u ic={{iload}}
Cv5 v5 0 {{88u*{{kv}}}} ic=5.1
XD29 v5 0 SMAJ6
R53 v5 s5 {n(R('R53'))}
R54 s5 0 {n(R('R54'))}
C57 s5 0 {n(C('C57'))} ic=2.277
R23 v5 ov2 {n(R('R23'))}
R24 ov2 0 {n(R('R24'))}
Vx vx 0 2
XU6 v5 p5 vx ov2 vx pg2 dv2 TPS259474L ilim={n(IL('R27'))} ton0=1 v0=5.1
XU11 v5 p5 vx ov2 vx pg2b dv11 TPS259474L ilim={n(IL('R61'))} ton0=1 v0=5.1
C50 dv2 0 {n(C('C50'))} ic=10
Cd11 dv11 0 1p ic=10
Rpg pg2 vx 10k
Rpgb pg2b vx 10k
C49 p5 0 10u ic=5.05
Co3 p5 o3e 3.2m ic=5.05
Ro3 o3e 0 6m
Rload p5 0 {{5/max(iload,0.01)}}
Bi2t 0 i2t I=i(L2)*i(L2)*1u
Ci2t i2t 0 1u ic=0
{U5}{SS54}{T6}'''.replace('{88u*{kv}}','{88u*kv}'),
'''meas tran v5_peak max v(v5)
meas tran p5_peak max v(p5)
meas tran i_l2_peak max i(l2)
meas tran t_u4_off when v(q4)=0.5 rise=1
meas tran v5_end find v(v5) at=1.9m
meas tran i2t_f10 max v(i2t)
meas tran bus_end find v(bus) at=1.9m''','50n 2m 0 50n',
[('rs','50m',''),('iload','1','A'),('kv','0.7','V5 ceramic share left as the rail rises, ASSUMED')])
# 15 power down
save('15_power_down_reverse','Power down: OUT3 stays charged and U12 body diode feeds P5',
'''U2 stops at 1 ms. U6/U11 block reverse current, P5 has bleeders R28 and R29+D12, OUT3 has 3000 uF and no bleeder.
Limit: TPS25983 OUT absolute maximum is VIN + 0.3 V. U15/OUT2 and U17/OUT8 have the same arrangement. ds=1 adds a Schottky from OUT3 to P5 (the fix).''',
f'''Bsrc 0 v5 I=time<1m ? max(-2,min(8.4,(5.1-V(v5))/8m)) : -V(v5)/20
Cv5 v5 0 {{88u*0.9}} ic=5.1
R21 v5 en2 {n(R('R21'))}
R22 en2 0 {n(R('R22'))}
R25 p5 th2 {n(R('R25'))}
R26 th2 0 {n(R('R26'))}
C50 dv2 0 {n(C('C50'))} ic=10
Cd11 dv11 0 1p ic=10
XU6 v5 p5 en2 0 th2 pg2 dv2 TPS259474L ilim={n(IL('R27'))} ton0=1 v0=5.1
XU11 v5 p5 pg2 0 th2 rdy2 dv11 TPS259474L ilim={n(IL('R61'))} ton0=1 v0=5.1
R30 p5 pg2 {n(R('R30'))}
R31 pg2 0 {n(R('R31'))}
R62 pg2 rdy2 {n(R('R62'))}
Crd rdy2 0 20p ic=2.9
C49 p5 0 {{{n(C('C49')+C('C62'))}*0.9}} ic=5.1
R28 p5 0 {n(R('R28'))}
* D12 green LED path through R29: about 2 V LED
Bled p5 0 I=V(pg2)>1 ? max(0,V(p5)-2)/{n(R('R29'))} : 0
Biq p5 0 I=0.3m*min(1,max(0,V(p5)))
XU12 p5 o3 rdy2 dvpc TPS259830L ilim={n(IA('R63'))} ton0=1 v0=5.1
C61 dvpc 0 {n(C('C61'))} ic=10
Co3 o3 o3e {n(C('C129')+C('C130')+200e-6)} ic=5.05
Ro3 o3e 0 6m
Rload o3 0 {{rload}}
Dfix o3 pfx SSF
Bfix pfx p5 I={{ds}}*V(pfx,p5)/1m
Rfix pfx 0 10meg
.model SSF D(IS=3e-6 N=1.05 RS=25m)
Bdif dif 0 V=V(o3)-V(p5)
Rdif dif 0 1meg
{U5}{U12}''',
'''meas tran out_minus_in_max max v(dif) from=1.5m to=400m
meas tran i_reverse_u12 min i(v.xu12.vs) from=1.5m to=400m
meas tran j3_at_400ms find v(o3) at=399m''','10u 400m 0 10u',
[('rload','100k','ohm. 100k = nothing connected, 7 = 0.7 A'),('ds','0','1 = add Schottky')])
# 16 inductive load / fan back drive
save('16_inductive_and_backdrive','Switch-off with an inductive J3 load, and airflow driving the fans into a powered-off board',
'''Part A: U12 opens while lload carries current at J3 (lead plus winding, no freewheel diode in the load). OUT3 may swing below 0 V: limit is -0.8 V for U12 OUT. D13 is the only clamp there.
Part B: ibd (all fans together) is pushed into OUT2 by windmilling fans with an open-circuit voltage vbd while the board is off. Limits: C126-C128 16 V, D9 14.4 V breakdown, U15 OUT = IN + 0.3 V.''',
f'''* part A
Vp5 p5 0 5.05
Ven en 0 PWL(0 2 100u 2 101u 0)
XU12 p5 o3 en dvpc TPS259830L ilim={n(IA('R63'))} ton0=1 v0=5.05
C61 dvpc 0 {n(C('C61'))} ic=10
Co3 o3 o3e {{cbank}} ic=5.0
Ro3 o3e 0 6m
XD13 o3 0 SMAJ6
Lload o3 ld {{lload}} ic={{iload}}
Rload ld 0 {{5/iload}}
* part B
Bbd 0 o2 I=min({{ibd}},max(0,({{vbd}}-V(o2))/2))
Co2 o2 0 1.7m ic=0
R107 o2 0 {n(R('R107'))}
Rlt o2 0 3k
XD9 o2 0 SMAJ13A
* Q5 body diode, U15 body diode, F2, P12 node and its bleeders
DQ5b o2 st DBX
Rpre st o2 {n(par('R98','R99','R100'))}
DU15b st p12 DBX
.model DBX D(IS=1e-10 N=1.05 RS=5m)
C46 p12 0 11u ic=0
R17 p12 0 {n(R('R17'))}
R18 p12 led {n(R('R18'))}
Dled led 0 DLED
.model DLED D(IS=1e-18 N=2)
R14 p12 0 90k
{U12}{T6}{T13}''',
'''meas tran o3_min min v(o3)
meas tran o2_max max v(o2)
meas tran p12_max max v(p12)''','20u 400m 0 20u',
[('iload','5','A'),('lload','1m','H'),('cbank','3.2m','F'),('ibd','0.5','A'),('vbd','14','V')])
# 17 short, breaker opens, inductor dumps, does U8 latch the whole board
save('17_short_then_overshoot','Dead short on J8 (or J3), breaker opens, stored inductor current lifts the raw rail toward the U8 trip',
'''Constant on-time converter with real L and ceramics, short at the connector, U7/U16 trip, then U8 comparator with its 1 nF filter.
Default is the 3.3 V rail. For the 5 V rail: vset=5.1 lx=3.3u rtop=12400 cbk=3.2m cbc=200u ov nominal 5.60 V.
README says a J8 fault stops J8 only. If s_peak passes 2.5 V for longer than the 1 us comparator delay the OFF latch stops the WHOLE board.
ASSUMED: on-time control law, 0.25 us minimum off time, kv ceramic share.''',
f'''Vin vin 0 24
Bsw sw 0 V=V(q)>0.5 ? 24-26m*i(Lx) : -12m*i(Lx)
Lx sw rail {{lx}} ic={{iload}}
Rlx rail 0 1meg
Bq 0 q I=20m*((V(q)>0.5 ? (V(ton)<1 ? 1 : 0) : (V(trg)>0.5 ? 1 : 0))-V(q))
Cq q 0 0.1n ic=0
Bton 0 ton I=V(q)>0.5 ? 1u*{{fsw}}*24/{{vset}} : -V(ton)*50
Cton ton 0 1u ic=0
Btoff 0 toff I=V(q)>0.5 ? -V(toff)*50 : (V(toff)<2 ? 1u/0.25u : 0)
Ctoff toff 0 1u ic=0
Bil il 0 V=i(Lx)
Ril il ilf 1k
Cil ilf 0 20n ic={{iload}}
Btrg trg 0 V=u({{vset}}-V(rail)-10m*(V(il)-V(ilf)))*u(V(toff)-1)*u({{ival}}-V(il))
Rtrg trg 0 1meg
Cr rail re {{89u*kv}} ic={{vset}}
Rre re 0 1m
RTOP rail smon {{rtop}}
R56 smon 0 10k
C58 smon 0 {{cflt}} ic={{vset*10000/(10000+rtop)}}
Bcmp 0 cmp I=V(smon)>{{vref}} ? 1u/1u : -V(cmp)*5
Ccmp cmp 0 1u ic=0
Boff 0 off I=1m*((u(V(cmp)-1)+u(V(off)-0.5)>0.5 ? 1 : 0)-V(off))
Coff off 0 0.1n ic=0
XA rail p vx 0 vx pga dva TPS259474L ilim={{ibr}} ton0=1 v0={{vset}}
XB rail p vx 0 vx pgb dvb TPS259474L ilim={{ibr}} ton0=1 v0={{vset}}
Vx vx 0 2
Cda dva 0 10n ic={{vset+5}}
Cdb dvb 0 1p ic={{vset+5}}
Rpga pga vx 10k
Rpgb pgb vx 10k
Cp p 0 10u ic={{vset}}
Dp 0 p SS54
XL p o vx dvl TPS259830L ilim={{ilm}} ton0=1 v0={{vset}}
Cdl dvl 0 47n ic={{vset+5}}
Cbc o oc {{cbc}} ic={{vset-0.03}}
Lbc oc ocr 0.8n
Rbc ocr 0 1m
Cbk o ok1 {{cbk}} ic={{vset-0.03}}
Lbk ok1 ok2 3n
Rbk ok2 0 4m
Bload o 0 I={{iload}}*min(1,max(0,V(o)))
Lsh o ls1 {{lsh}} ic=0
Rsh ls1 ls2 {{rsh+2m}}
Bshs ls2 0 I=V(ls2)*(1m+2000*0.5*(1+tanh((time-60u)/50n)))
{U5}{U12}{SS54}''',
'''meas tran rail_before avg v(rail) from=40u to=58u
meas tran il_max max i(lx) from=60u to=200u
meas tran i_limiter_peak max i(v.xl.vs) from=59u to=200u
meas tran rail_peak max v(rail) from=60u to=250u
meas tran s_peak max v(smon) from=60u to=250u
meas tran breaker_latched max v(xa.lat)
meas tran board_off max v(off)''','10n 250u 0 10n',
[('vset','3.384','V'),('lx','2.2u','H'),('fsw','500k','Hz'),('rtop','4750','R55 (R53 = 12.4k for 5 V)'),('vref','2.5','U9. Worst case with drift and offset 2.479'),('ival','7.5','valley limit 6.3-8.6 A'),('ibr','3.498','per breaker'),('ilm',n(IA('R82')),'U17'),('kv','0.95','ceramic share'),('iload','3','A before the short'),('cbk','4.5m','polymer bank'),('cbc','375u','ceramic bank'),('cflt',n(C('C58')),'C58. Use 1n (C57) for the 5 V cases'),('rsh','1m',''),('lsh','20n','')])
# 18 supervised system start
save('18_supervised_start','Whole-board averaged start: U4, PG24, DELAY, J8 and 12 V undervoltage latches, slow ramps, dips and a held input',
'''Input: 0 to vh in tr, held at vh for thold, then to 24 V in tr2, dip to vd for td at tdip.
Converters are averaged sources that follow BUS24. U7, U17, U5, U15 and Q5 are reduced to their enable logic, ramps and drops.
Good result: j8_end near 3.35, out2_end near 12, latch nodes 0. pgf=1 makes PGOOD float below 4.2 V only (data sheet), pgfv sets that voltage.
Thermal channels, TESTOK and U8 are NOT included. U17 and U15 current limits are NOT included either: J8 overload needs rl8 of 0.1 ohm or less here.''',
f'''Vsrc raw0 0 PWL(0 0 {{tr}} {{vh}} {{tr+thold}} {{vh}} {{tr+thold+tr2}} 24 {{tdip}} 24 {{tdip+20u}} {{vd}} {{tdip+td}} {{vd}} {{tdip+td+20u}} 24)
Rs raw0 raw 60m
* Q1 as an ideal rectifier plus 8 mohm channel: reverse current is allowed while PRE24 is above 3 V
Bq1 raw pre I=V(raw)>V(pre) ? min(200,(V(raw)-V(pre))/20m) : (V(raw)-V(pre))/20m*min(1,max(0,V(pre)-2))
C42 pre 0 20u ic=0
R43 pre aux {n(R('R43'))}
Caux aux 0 0.7u ic=0
Daux 0 aux Z12
Biaux aux 0 I=min(1,max(0,V(aux)/2))*5.5m
* U9 2.5 V shunt through R44
R44 aux vref {n(R('R44'))}
Bvref vref 0 I=max(0,(V(vref)-2.5)/0.3)
Cvref vref 0 10n ic=0
R2 pre uv {n(R('R2'))}
R3 uv 0 {n(R('R3'))}
R4 pre ov {n(R('R4'))}
R5 ov 0 {n(R('R5'))}
C44 slew 0 {n(C('C44'))} ic=0
R7 bus pgth {n(R('R7'))}
R8 pgth 0 {n(R('R8'))}
Vsh shdn 0 2.5
XU4 pre bus uv ov slew pgth pg shdn TPS26630 iol={n(ILIM4)}
Cbus bus 0 157u ic=0
Bload bus 0 I={{pw}}/max(V(bus),8)*min(1,max(0,(V(bus)-6)/2))+0.5m*V(bus)
* DELAY
R127 pg delay {n(R('R127'))}
R125 vref delay {n(R('R125'))}
R126 delay 0 {n(R('R126'))}
C149 delay 0 {n(C('C149'))} ic=0
* 3.3 V chain. V33 follows BUS24 above 4.2 V, P33 ramps in 17 ms, READY3 has C104 100n, OUT8 ramps at 0.098 V/ms
Bv33 v33 0 V=min(3.384,max(0,V(bus)-1))*min(1,max(0,(V(bus)-4)/0.5))
Bp33 0 p33 I=min(2.2m+V(p33)/500,max(0,(V(v33)-V(p33))/0.05))-V(p33)/500
Cp33 p33 0 11u ic=0
Bpg3 pg3s 0 V=V(p33)>2.7 ? V(p33)*0.909 : 0
R41 pg3s pg3 9.1k
R81 pg3 ready3 {n(R('R81'))}
C104 ready3 0 {n(C('C104'))} ic=0
Bu26 ready3 0 I=V(aux)>2 ? V(ready3)*0.5*(1+tanh((V(delay)-V(j8uv))/2m))/70 : 0
Ben8 0 en8 I=1m*(u(V(ready3)-(V(en8)>0.5 ? 1.1 : 1.2))-V(en8))
Cen8 en8 0 10n ic=0
Bo8 0 o8 I=V(en8)>0.5 ? min(0.47+V(o8)/{{rl8}},max(0,(V(p33)-V(o8))/0.02)) : 0
Co8 o8 0 4.8m ic=0
RL8 o8 0 {{rl8}}
R121 o8 j8uv {n(R('R121'))}
R122 j8uv 0 {n(R('R122'))}
R128 vref j8uv {n(R('R128'))}
C147 j8uv 0 {n(C('C147'))} ic=0
* 12 V chain
Bv12 v12 0 V=min(12.06,max(0,V(bus)-1.2))
Ben5 0 en5 I=1m*(u(V(v12)-(V(en5)>0.5 ? 8.5 : 9.36))-V(en5))
Cen5 en5 0 10n ic=0
Bp12 0 p12 I=(V(en5)>0.5 ? min(2.2m+V(p12)/2500,max(0,(V(v12)-V(p12))/0.05)) : 0)-V(p12)/2500
Cp12 p12 0 11u ic=0
Bpg1 pg1s 0 V=V(p12)>10.5 ? V(p12)*0.2326 : 0
R19 pg1s pg1 7.7k
R60 pg1 ready1 {n(R('R60'))}
C103 ready1 0 {n(C('C103'))} ic=0
Bu28 ready1 0 I=V(aux)>2 ? V(ready1)*0.5*(1+tanh((V(delay)-V(j2uv))/2m))/70 : 0
Ben15 0 en15 I=1m*(u(V(ready1)-(V(en15)>0.5 ? 1.1 : 1.2))-V(en15))
Cen15 en15 0 10n ic=0
* Q5 gate network from VIN1, source follower, 2.3 V gate drop, U15 limit 5.2 A
R95 bus g12 {n(R('R95'))}
R96 g12 0 {n(R('R96'))}
C109 g12 0 {n(C('C109')+C('C110'))} ic=0
Bq7 g12 0 I=V(en15)>0.5 ? 0 : V(g12)/1k
Bo2 0 o2 I=V(en15)>0.5 ? min(5.2,max(0,(min(V(p12),V(g12)-2.3)-V(o2))/0.02)) : 0
Co2 o2 0 1.72m ic=0
RL2 o2 0 {{rl2}}
R129 o2 j2uv {n(R('R129'))}
R130 j2uv 0 {n(R('R130'))}
R131 vref j2uv {n(R('R131'))}
C150 j2uv 0 {n(C('C150'))} ic=0
{U4.replace('V(in)>4.2 ? (V(pgo)','V(in)>{pgfv} ? (V(pgo)').replace('ton0=0','ton0=0 pgfv=4.2')}{Z12}'''.replace('TPS26630 iol=%s'%n(ILIM4),'TPS26630 iol=%s pgfv={pgfv}'%n(ILIM4)),
'''meas tran t_bus_on when v(bus)=12 rise=1
meas tran pre_at_on find v(pre) when v(bus)=2 rise=1
meas tran bus_before_dip find v(bus) at=1.999
meas tran j8_end find v(o8) at=3.499
meas tran out2_end find v(o2) at=3.499
meas tran delay_end find v(delay) at=3.499
meas tran j8uv_end find v(j8uv) at=3.499
meas tran j2uv_end find v(j2uv) at=3.499
meas tran bus_end find v(bus) at=3.499''','100u {tend} 0 100u',
[('vh','24','held input level'),('tr','10m','first rise time'),('thold','1m','hold time'),('tr2','1m','rise from the held level to 24 V'),('tdip','2',''),('td','1m','dip length'),('vd','24','dip level, 24 = no dip'),('tend','3.5',''),('pw','10','W on BUS24'),('rl8','6.8','ohm on J8'),('rl2','12','ohm on the fan rail'),('pgfv','4.2','U4 PGOOD pulls low above this input voltage')])

# 14b U3 high side short, built from deck 14
t=(D/'14_u2_high_side_short.cir').read_text()
for x,y in (('U2 high-side switch fails short: 24 V reaches V5 through L2','U3 high-side switch fails short: 24 V reaches V3V3 through L3'),('L2 sw v5 3.3u','L2 sw v5 2.2u'),('XD29 v5 0 SMAJ6','XD29 v5 0 SMAJ5'),('RF10 bus vin2 45m','RF10 bus vin2 86m'),
    ('ic=5.1','ic=3.384'),('ic=5.05','ic=3.36'),('C57 s5 0 '+n(C('C57')),'C58 s5 0 '+n(C('C58'))),('ic=2.277','ic=2.294'),('ic=10','ic=8.384'),('v0=5.1','v0=3.384'),('{5/max(iload,0.01)}','{3.3/max(iload,0.01)}'),
    ('R53 v5 s5 '+n(R('R53')),'R53 v5 s5 '+n(R('R55'))),('R23 v5 ov2 '+n(R('R23')),'R23 v5 ov2 '+n(R('R34'))),('J3 load maximum (Teensy VIN 5.5 V), F10 melting 0.53 A2s','3.3 V loads about 3.6-4 V, F11 melting 0.60 A2s'),('i2t_f10','i2t_f11')):
    assert x in t,x
    t=t.replace(x,y)
t=t.replace('.title','* node names keep the 5 V deck labels: v5 = V3V3, p5 = P33')+''
t=t.replace('* OVLO of','* Node names are those of deck 14: v5 = V3V3, p5 = P33.\n* OVLO of',1)+''
i=t.index('.control');t=t[:i].replace('.ends\n.options','.ends\n'+T5+'.options')+t[i:]
(D/'14b_u3_high_side_short.cir').write_text(t)

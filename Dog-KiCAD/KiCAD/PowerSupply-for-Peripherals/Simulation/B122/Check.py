"""B1.22 targeted screens. Behavioural models plus the TI TPS259830L SPICE model. No physical qualification."""
import csv,json,subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent;d=base.parent.parent;out=base/'Results';out.mkdir(exist_ok=True)
k='C:/Program Files/KiCad/10.0/bin/kicad-cli.exe';pcb=str(d/'PowerSupply.kicad_pcb');tmp=Path(tempfile.mkdtemp())
# B1.23 only adds bare test pads, so the B1.22 models still apply
if not any('(rev "%s")'%v in Path(pcb).read_text(encoding='utf8') for v in('B1.22','B1.23')):raise SystemExit('Board is not B1.22 or B1.23. Review the models first.')
jobs={'erc':[k,'sch','erc','--severity-all','--format','json','-o',str(tmp/'erc.json'),str(d/'PowerSupply.kicad_sch')],
'drc':[k,'pcb','drc','--refill-zones','--schematic-parity','--severity-all','--format','json','-o',str(tmp/'drc.json'),pcb]}
jobs|={n:[sys.executable,str(base/(n+'.py'))]+a for n,a in [('Supervisor',[]),('Step',[]),('Limits',[]),('PortTI',[]),('Fan',[]),('FanSpice',[]),('Heat',[pcb]),('Copper',[pcb])]}
run={n:subprocess.Popen(c,stdout=(tmp/n).open('w'),stderr=subprocess.STDOUT) for n,c in jobs.items()}
bad=[n for n,p in run.items() if p.wait()]
if bad:raise SystemExit('Failed: '+', '.join(bad)+'. Logs in '+str(tmp))
rows=lambda n:list(csv.DictReader((out/n).open()))
e=json.loads((tmp/'erc.json').read_text(encoding='utf8'));r=json.loads((tmp/'drc.json').read_text(encoding='utf8'))
L=['B1.22 engineering hold. Numerical screens only.','ERC %d, DRC %d, unconnected %d, schematic differences %d.'%(sum(len(s['violations']) for s in e['sheets']),len(r['violations']),len(r['unconnected_items']),len(r['schematic_parity']))]
S=rows('Supervisor.csv');normal=('ramp','dip','input','hot start','cold start','power cycle')
for b in('B1.18','B1.22'):
    q=[x for x in S if x['board']==b and x['case'].startswith(normal)];n=sum(int(x['runs']) for x in q)
    L.append('%s supervisor, normal starts, dips and interruptions: %d of %d runs end with every output on.'%(b,sum(min(int(x['main_supply_on']),int(x['J8_on']),int(x['J2_on'])) for x in q),n))
for x in S:
    if x['board']=='B1.22' and not x['case'].startswith(normal):L.append('%s: main supply on %s, J8 on %s, J2 on %s of %s.'%(x['case'],x['main_supply_on'],x['J8_on'],x['J2_on'],x['runs']))
for x in rows('Limits.csv'):L.append('J3 limits, %s ohm: limiter %s A, breaker pair %s A nominal. Lowest with tolerances %s A. Carries 5 A in %s %% of draws, limiter acts first in %s %%.'%(x['setting'],x['limiter_nominal_A'],x['breaker_pair_nominal_A'],x['lowest_A'],x['carries_5A_pct'],x['limiter_acts_first_pct']))
for x in rows('J3-TI.csv'):L.append('J3 TI model, %s: PG at %s ms, peak while starting %s A, final %s A at %s V, %s.'%(x['case'],x['PG_ms'],x['peak_start_A'],x['final_A'],x['final_V'],x['state']))
D=rows('Dynamic.csv')
for u in('U1','U2','U3'):L.append('%s averaged load-step envelope %.3f to %.3f V.'%(u,min(float(x['min_remote']) for x in D if x['rail']==u),max(float(x['max_remote']) for x in D if x['rail']==u)))
for x in rows('KiPI.csv'):
    if x['Net'] in('/V5','/P5','/OUT3','/OUT2','/OUT8','/GND') or x['Net'].startswith('/FAN'):L.append('Copper %s to %s at %s A: %s mV, busiest via %s A.'%(x['Net'],x['Load'],x['A'],x['drop_mV_20C'],x['max_via_A']))
for x in rows('Thermal.csv'):L.append('40 C, %s, sink %s K/W, h %s: loss %s W, peak %s C, RT1-RT4 %s %s %s %s C, trips %s.'%(x['case'],x['sink_K_W'] or 'none',x['h_W_m2K'],x['loss_W'],x['peak_board_C'],x['RT1'],x['RT2'],x['RT3'],x['RT4'],x['inhibit']))
for x in rows('Fan.csv'):L.append('Fan speed at %s V: %s Hz nominal, %s to %s Hz with tolerances. Duty %s %% at minimum (%s to %s %%), %s %% at a quarter turn, %s %% at half, 100 %% from about three quarters. Lowest maximum %s %%.'%(x['V'],x['f_nominal_Hz'],x['f_low_Hz'],x['f_high_Hz'],x['duty_min_pct'],x['duty_min_low'],x['duty_min_high'],x['duty_quarter'],x['duty_half'],x['duty_max_low']))
for x in rows('FanSpice.csv'):L.append('Fan ngspice at %s V, %s pF crosstalk: %.0f Hz, duty %s %%, PWM low %.2f V.'%(x['V'],x['crosstalk_pF'],float(x['f_Hz']),' '.join('%.1f'%float(x['duty_%d'%k]) for k in(0,25,50,75,100)),float(x['PWM_low_V'])))
L.append('Hold for bench tests. See Pre-order-review.md.');(out/'Review.txt').write_text('\n'.join(L)+'\n');print('\n'.join(L))

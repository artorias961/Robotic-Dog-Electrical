"""B1.18 targeted screens. Behavioural models, no physical qualification."""
import csv,json,subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent;d=base.parent.parent;out=base/'Results';out.mkdir(exist_ok=True)
k='C:/Program Files/KiCad/10.0/bin/kicad-cli.exe';pcb=str(d/'PowerSupply.kicad_pcb');tmp=Path(tempfile.mkdtemp())
if '(rev "B1.18")' not in Path(pcb).read_text(encoding='utf8'):raise SystemExit('Board is not B1.18. Review the models first.')
jobs={'erc':[k,'sch','erc','--severity-all','--format','json','-o',str(tmp/'erc.json'),str(d/'PowerSupply.kicad_sch')],
'drc':[k,'pcb','drc','--refill-zones','--schematic-parity','--severity-all','--format','json','-o',str(tmp/'drc.json'),pcb]}
jobs|={n:[sys.executable,str(base/(n+'.py'))]+a for n,a in [('Supervisor',[]),('Step',[]),('Filter',[]),('LegStart',[]),('Heat',[pcb]),('Copper',[pcb])]}
run={n:subprocess.Popen(c,stdout=(tmp/n).open('w'),stderr=subprocess.STDOUT) for n,c in jobs.items()}
bad=[n for n,p in run.items() if p.wait()]
if bad:raise SystemExit('Failed: '+', '.join(bad)+'. Logs in '+str(tmp))
rows=lambda n:list(csv.DictReader((out/n).open()))
e=json.loads((tmp/'erc.json').read_text(encoding='utf8'));r=json.loads((tmp/'drc.json').read_text(encoding='utf8'))
L=['B1.18 engineering hold. Numerical screens only, behavioural IC models.','ERC %d, DRC %d, unconnected %d, schematic differences %d.'%(sum(len(s['violations']) for s in e['sheets']),len(r['violations']),len(r['unconnected_items']),len(r['schematic_parity']))]
S=rows('Supervisor.csv');normal=('ramp','dip','input','hot start','cold start','power cycle')
for b in('B1.17','B1.18'):
    q=[x for x in S if x['board']==b and x['case'].startswith(normal)];n=sum(int(x['runs']) for x in q)
    L.append('%s supervisor, normal starts, dips and interruptions: %d of %d runs end with every output on.'%(b,sum(min(int(x['main_supply_on']),int(x['J8_on']),int(x['J2_on'])) for x in q),n))
for x in S:
    if x['board']=='B1.18' and not x['case'].startswith(normal):L.append('%s: main supply on %s, J8 on %s, J2 on %s of %s.'%(x['case'],x['main_supply_on'],x['J8_on'],x['J2_on'],x['runs']))
for q in(0,.1,.25,.35):L.append('Leg start with %.2f A load: longest limiting %.2f ms. TPS2553-1 can latch from 3 ms.'%(q,max(float(x['longest_limiting_ms']) for x in rows('LegStart.csv') if float(x['load_A'])==q)))
D=rows('Dynamic.csv')
for u in('U1','U2','U3','U13'):L.append('%s averaged load-step envelope %.3f to %.3f V.'%(u,min(float(x['min_remote']) for x in D if x['rail']==u),max(float(x['max_remote']) for x in D if x['rail']==u)))
for x in rows('Thermal.csv'):
    if x['case'] in('full','PC+legs only'):L.append('40 C, %s, sink %s K/W, h %s: peak %s C, RT1-RT4 %s %s %s %s C, trips %s.'%(x['case'],x['sink_K_W'] or 'none',x['h_W_m2K'],x['peak_board_C'],x['RT1'],x['RT2'],x['RT3'],x['RT4'],x['inhibit']))
L.append('Hold for bench tests. See Pre-order-review.md.');(out/'Review.txt').write_text('\n'.join(L)+'\n');print('\n'.join(L))

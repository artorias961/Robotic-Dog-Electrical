from pathlib import Path
import csv,sys,subprocess,hashlib,json,os
base=Path(__file__).resolve().parent
d=base.parent.parent
out=base/'Results';out.mkdir(exist_ok=True)
k=Path('C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
pcb=d/'PowerSupply.kicad_pcb'
sch=d/'PowerSupply.kicad_sch'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
expected={'PowerSupply.kicad_pcb': 'ce5b83548c17ed2520bd841d3fe7fd70c91547303aa575e89c0601e2bc63a9c6', 'PowerSupply.kicad_sch': '9fa49c26feb50e5c3216f38d0b86e9812fc257a89ad64fa38ab5bdf7fb18591c', 'BOM.csv': 'fa9380e8315b0e3792b0f9f5ce96095dfd89f7da05e2cfb1577b64904b602bbd', 'JLC-BOM.csv': 'd88cb1186d23649a44ed5b804d52abd999be369eb84df0f34c4d0e20fe5a792e', 'JLC-CPL.csv': 'c93a8ef75b0568311afd07a9873b6ceba7470492970b36db3b2c6d033ecae418'}
def verify():
 for n,h in expected.items():
  if sha(d/n)!=h:raise SystemExit(n+' changed. Review models and update hashes first.')
def run(args,name):
 print(name,flush=True)
 with (out/name).open('w',encoding='utf8') as f:subprocess.run(args,cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
def rows(n):return list(csv.DictReader((out/n).open(encoding='utf-8-sig')))
def report():
 verify()
 for n,count in [('Start',9),('FaultCheck',1),('Leg-pulse',648),('Bare',30),('Dynamic',30),('Slew',48),('Thermal',2),('LegLC',135)]:
  if len(rows(n+'.csv'))!=count:raise RuntimeError(n+' incomplete')
 bands={'U1':(11.4,12.6),'U2':(4.75,5.25),'U3':(3.135,3.465),'U13':(4.75,5.25)}
 text=['B1.15 • Engineering hold. Check regulation, short pulses and Q5 SOA on hardware.']
 for name,mode in [('Bare','step'),('Bare','boot'),('Dynamic','step'),('Dynamic','boot'),('Slew','slew'),('Slew','1ms')]:
  cases=[q for q in rows(name+'.csv') if q['profile']==mode]
  bad=sum(float(q['min_remote'])<bands[q['rail']][0] or float(q['max_remote'])>bands[q['rail']][1] for q in cases)
  text.append(f'{name} {mode} outside rail band in {bad} of {len(cases)} surrogate cases')
 cases=rows('Leg-pulse.csv')
 text.append(f"Nominal shared fast trip threshold crossings {sum(a['crosses_nominal_fast_threshold']=='True' for a in cases)}/{len(cases)}")
 for q in rows('Start.csv')+rows('FaultCheck.csv'):
  text.append(' '.join([q['IC'],q['case'],q['external_uF']+'uF',q['solve'],'Vport='+q['Vport_final'],'peak source A='+q['peak_source_A']]))
 text.append('Do not use shorted peak current or energy estimates for part ratings.')
 (out/'Review.txt').write_text('\n'.join(text)+'\n',encoding='utf8')
 (out/'status.txt').write_text('B1.15 results available. HOLD. Check solver completion in Review.txt. See Review.txt and Simulation/README.md.\n'+json.dumps(expected,indent=2))
 print('\n'.join(text[1:]))
if __name__=='__main__':
 verify()
 os.environ.update(OPENBLAS_NUM_THREADS='1',MPLCONFIGDIR=str(Path(os.environ['TEMP'])/'DogB115-plot'))
 (out/'status.txt').write_text('INCOMPLETE. Prior results may be stale.')
 run([k,'sch','erc','--exit-code-violations','-o',out/'ERC.txt',sch],'ERC.log')
 run([k,'pcb','drc','--refill-zones','--schematic-parity','--exit-code-violations','-o',out/'DRC.txt',pcb],'DRC.log')
 for n in ['Copper14','PC','Budget','Heat','Start','FaultCheck','Bare','Step','Slew','Branch','Filter']:
  run([sys.executable,base/(n+'.py')]+([pcb] if n in ('Copper14','PC','Heat') else []),'Copper-results.txt' if n=='PC' else n+'.log')
 report()

from pathlib import Path
import csv,sys,subprocess,hashlib,json,os
base=Path(__file__).resolve().parent
d=base.parent.parent
out=base/'Results';out.mkdir(exist_ok=True)
k=Path('C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
pcb=d/'PowerSupply.kicad_pcb'
sch=d/'PowerSupply.kicad_sch'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
expected={'PowerSupply.kicad_pcb': 'fec058ac80bbbd7e74dc5db880d75eca85052d4b082eaff24ac74f7e6601195a', 'PowerSupply.kicad_sch': '036ff99dba895c7582ade55faa34d1c08a6b212c202c594c71b80e058463928d', 'BOM.csv': 'c10d8f407e09698ffa182bb1e80186e9c3986fe8b988c5d91e917d97b232a0af', 'JLC-BOM.csv': 'a2c0beb95dc28160cd7ac258b23f760aefede2ede499a7f7ce0d7f9b1da25b60', 'JLC-CPL.csv': 'e32fed71fc4df5ba38826f2e85bb7029d62ddc67daef31c3ac2e4c17c7bb554f'}
def verify():
 for n,h in expected.items():
  if sha(d/n)!=h:raise SystemExit(n+' changed. Review models and update hashes first.')
def run(args,name):
 print(name,flush=True)
 with (out/name).open('w',encoding='utf8') as f:subprocess.run(args,cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
def rows(n):return list(csv.DictReader((out/n).open(encoding='utf-8-sig')))
def report():
 verify()
 for n,count in [('Start',9),('FaultCheck',1),('Leg-pulse',648),('Dynamic',30),('Slew',48),('Thermal',2),('LegLC',135)]:
  if len(rows(n+'.csv'))!=count:raise RuntimeError(n+' incomplete')
 bands={'U1':(11.4,12.6),'U2':(4.75,5.25),'U3':(3.135,3.465),'U13':(4.75,5.25)}
 text=['B1.14 • Engineering hold. Check regulation, short pulses and Q5 SOA on hardware.']
 for name,mode in [('Dynamic','step'),('Dynamic','boot'),('Slew','slew'),('Slew','1ms')]:
  cases=[q for q in rows(name+'.csv') if q['profile']==mode]
  bad=sum(float(q['min_remote'])<bands[q['rail']][0] or float(q['max_remote'])>bands[q['rail']][1] for q in cases)
  text.append(f'{mode} outside rail band in {bad} of {len(cases)} surrogate cases')
 cases=rows('Leg-pulse.csv')
 text.append(f"Nominal shared fast trip threshold crossings {sum(a['crosses_nominal_fast_threshold']=='True' for a in cases)}/{len(cases)}")
 for q in rows('Start.csv')+rows('FaultCheck.csv'):
  text.append(' '.join([q['IC'],q['case'],q['external_uF']+'uF',q['solve'],'Vport='+q['Vport_final'],'peak source A='+q['peak_source_A']]))
 text.append('Do not use shorted peak current or energy estimates for part ratings.')
 (out/'Review.txt').write_text('\n'.join(text)+'\n',encoding='utf8')
 (out/'status.txt').write_text('B1.14 targeted run finished. HOLD. See Review.txt and Simulation/README.md.\n'+json.dumps(expected,indent=2))
 print('\n'.join(text[1:]))
if __name__=='__main__':
 verify()
 os.environ.update(OPENBLAS_NUM_THREADS='1',MPLCONFIGDIR=str(Path(os.environ['TEMP'])/'DogB114-plot'))
 (out/'status.txt').write_text('INCOMPLETE. Prior results may be stale.')
 run([k,'sch','erc','--exit-code-violations','-o',out/'ERC.txt',sch],'ERC.log')
 run([k,'pcb','drc','--refill-zones','--schematic-parity','--exit-code-violations','-o',out/'DRC.txt',pcb],'DRC.log')
 for n in ['Copper14','PC','Budget','Heat','Start','FaultCheck','Step','Slew','Branch','Filter']:
  run([sys.executable,base/(n+'.py')]+([pcb] if n in ('Copper14','PC','Heat') else []),'Copper-results.txt' if n=='PC' else n+'.log')
 report()

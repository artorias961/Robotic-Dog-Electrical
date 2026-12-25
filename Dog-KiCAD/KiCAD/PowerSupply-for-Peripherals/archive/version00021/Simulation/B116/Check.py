from pathlib import Path
import csv,sys,subprocess,hashlib,json,os
base=Path(__file__).resolve().parent
d=base.parent.parent
out=base/'Results';out.mkdir(exist_ok=True)
k=Path('C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
pcb=d/'PowerSupply.kicad_pcb'
sch=d/'PowerSupply.kicad_sch'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
expected={'PowerSupply.kicad_pcb': '2d018f65d5327035ab55c2277964ae35c52ef824bd2ad92ed85390bb4d031db1', 'PowerSupply.kicad_sch': 'd9776b7f6bf1e824ee98fc1c25849180504e99c241b1137da30f2a83e2f4ea56', 'BOM.csv': 'c625995cc84554d55a3f8ea7ae217dfffe107a3416445019606715d8869b1d5c', 'JLC-BOM.csv': 'e7a754fb9e261969aab8996a846a16acd1afe153dba5edcc113503439755f088', 'JLC-CPL.csv': 'a600feb857645bf5223efd1a50340e7cdb8ab08f753501d846cb1054d72fc64d', 'Secondary-BOM.csv': '2a4745393110efa9574ae9ff75760ab9acd8b0df857f4539c5b4b16b7d55a3f7'}
def verify():
 for n,h in expected.items():
  if sha(d/n)!=h:raise SystemExit(n+' changed. Review models and update hashes first.')
def run(args,name):
 print(name,flush=True)
 with (out/name).open('w',encoding='utf8') as f:subprocess.run(args,cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
def rows(n):return list(csv.DictReader((out/n).open(encoding='utf-8-sig')))
def report():
 verify()
 for n,count in [('Start',9),('FaultCheck',1),('Leg-pulse',648),('Live',1),('Dynamic',30),('Thermal',2),('LegLC',135)]:
  if len(rows(n+'.csv'))!=count:raise RuntimeError(n+' incomplete')
 bands={'U1':(11.4,12.6),'U2':(4.75,5.25),'U3':(3.135,3.465),'U13':(4.75,5.25)}
 text=['B1.16 • Engineering hold. Check regulation, short pulses and Q5 SOA on hardware.']
 for name,mode in [('Dynamic','step'),('Dynamic','boot')]:
  cases=[q for q in rows(name+'.csv') if q['profile']==mode]
  bad=sum(float(q['min_remote'])<bands[q['rail']][0] or float(q['max_remote'])>bands[q['rail']][1] for q in cases)
  text.append(f'{name} {mode} outside rail band in {bad} of {len(cases)} surrogate cases')
 cases=rows('Leg-pulse.csv')
 text.append(f"Nominal shared fast trip threshold crossings {sum(a['crosses_nominal_fast_threshold']=='True' for a in cases)}/{len(cases)}")
 for q in rows('Start.csv')+rows('FaultCheck.csv'):
  text.append(' '.join([q['IC'],q['case'],q['bank_or_extra_uF']+'uF',q['solve'],'Vport='+q['Vport_final'],'peak source A='+q['peak_source_A']]))
 a=rows('Live.csv')[0]
 text.append(f"Live J2 fault {a['solve']} — wire peak {a['wire_peak_A']} A, gate-source peak {a['Vgs_max']} V")
 text.append('Do not use shorted peak current or energy estimates for part ratings.')
 (out/'Review.txt').write_text('\n'.join(text)+'\n',encoding='utf8')
 (out/'status.txt').write_text('B1.16 results available. HOLD. Check solver completion in Review.txt. See Review.txt and Simulation/README.md.\n'+json.dumps(expected,indent=2))
 print('\n'.join(text[1:]))
if __name__=='__main__':
 verify()
 os.environ.update(OPENBLAS_NUM_THREADS='1',MPLCONFIGDIR=str(Path(os.environ['TEMP'])/'DogB116-plot'))
 (out/'status.txt').write_text('INCOMPLETE. Prior results may be stale.')
 run([k,'sch','erc','--exit-code-violations','-o',out/'ERC.txt',sch],'ERC.log')
 run([k,'pcb','drc','--refill-zones','--schematic-parity','--exit-code-violations','-o',out/'DRC.txt',pcb],'DRC.log')
 for n in ['Copper14','PC','Budget','Heat','Start','FaultCheck','Live','Step','Branch','Filter']:
  run([sys.executable,base/(n+'.py')]+([pcb] if n in ('Copper14','PC','Heat') else []),'Copper-results.txt' if n=='PC' else n+'.log')
 report()

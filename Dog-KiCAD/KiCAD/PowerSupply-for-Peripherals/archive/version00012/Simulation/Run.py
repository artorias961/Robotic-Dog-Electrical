from pathlib import Path
import sys,os,subprocess,shutil,hashlib,xml.etree.ElementTree as ET,json,csv,time
root=Path(__file__).resolve().parent
d=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parent
out=root/'Results';out.mkdir(exist_ok=True)
k=Path('C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
board=d/'PowerSupply.kicad_pcb'
v=d/'Validation'
leg=d.parent/'leg/leg.kicad_sch'
os.environ.update(OPENBLAS_NUM_THREADS='1',MPLCONFIGDIR=str(Path(os.environ['TEMP'])/'DogB112-plot'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(out/'status.txt').write_text('INCOMPLETE - previous results may remain.')
if sha(board)!='aa8d0e78a82edae9a6109ab46a08825a8268e597bfdc0c9e46967a619b676c43':raise SystemExit('Board changed. Revalidate geometry and assumptions before simulating.')
files=[board,d/'PowerSupply.kicad_sch',d/'BOM.csv',leg]
state={p.name:sha(p) for p in files}
(out/'status.txt').write_text('INCOMPLETE - check logs. Previous results may remain.\n'+json.dumps(state,indent=2))
if state!={'PowerSupply.kicad_pcb': 'aa8d0e78a82edae9a6109ab46a08825a8268e597bfdc0c9e46967a619b676c43', 'PowerSupply.kicad_sch': 'b6aeaf5e2c40e789364f1f814e2378f2c76829cb6beb5f069893ae7fb61f4c8d', 'BOM.csv': 'd1f931270a9ff1a72580756ba32c5d71d8c5a2c35f0077c1663b36ede7eaa875', 'leg.kicad_sch': 'b9939f2992a8cc16dcf329eeb2e1031a972629ac18e43e856c6584c5c4dfece5'}:raise SystemExit('Inputs changed. Review B1.12 assumptions before rerunning.')
def go(args,n,wd=out):
 print(n,flush=True)
 with open(out/n,'w',encoding='utf8')as f:
  subprocess.run(args,check=True,cwd=wd,stdout=f,stderr=subprocess.STDOUT)
for name,sch in [('Power',files[1]),('Leg',leg)]:
 go([k,'sch','erc','--exit-code-violations','-o',out/(name+'-ERC.txt'),sch],name+'-erc.log')
 go([k,'sch','export','netlist','--format','kicadxml','-o',out/(name+'.xml'),sch],name+'-net.log')
go([k,'pcb','drc','--refill-zones','--schematic-parity','--exit-code-violations','-o',out/'DRC.txt',board],'DRC.log')
def nets(f):return {(j.get('ref'),j.get('pin')):n.get('name') for n in ET.parse(out/f).findall('nets/net') for j in n}
a=nets('Leg.xml');b=nets('Power.xml')
assert a['C1','1']==a['U1','48']=='LEG_5V' and a['BT1','1']=='PowerSupply1+'
for u in ['U2','U3','U4']:
 assert a[u,'1']==a['U1','46']=='Vout' and a[u,'7']==a[u,'5']==a['BT1','1']
for i in range(4,8):assert b['F'+str(i),'1']=='/PLEG' and b['F'+str(i),'2']==b['J'+str(i),'2']
for u,t,j in [('U15','TP17','13'),('U12','TP18','13'),('U14','TP19','3'),('U17','TP20','13')]:assert b[u,j]==b[t,'1']
bom={r['Designator']:r for r in csv.DictReader(open(files[2],encoding='utf-8-sig'))}
assert len(bom)==236
for c in ET.parse(out/'Power.xml').findall('components/comp'):
 r=c.get('ref')
 if not r.startswith('TP'):assert c.findtext("fields/field[@name='LCSC']")==bom[r]['LCSC Part #']
for n in ['Copper','Rails','Thermal','Plot','Power-budget','Fault','Supervisor']:
 shutil.copyfile(v/(n+'.py'),out/(n+'.py'))
 go([sys.executable,out/(n+'.py'),board],n+'.txt')
 if n=='Copper':shutil.copyfile(out/'Copper.txt',out/'Copper-results.txt')
go([sys.executable,root/'KiPI_check.py',board],'KiPI.log')
go([sys.executable,root/'Screen.py'],'screen.log')
go([sys.executable,root/'Buck.py'],'Buck.log')
go([sys.executable,root/'TI.py'],'TI.log')
go([sys.executable,root/'Review.py'],'Review.log')
print((out/'Review.txt').read_text())
(out/'status.txt').write_text('RUN COMPLETE - engineering hold. Review TI-start.csv for incomplete cases.\n'+json.dumps(state,indent=2))
print('Finished. Read Results/status.txt and TI-start.csv. Engineering hold.')



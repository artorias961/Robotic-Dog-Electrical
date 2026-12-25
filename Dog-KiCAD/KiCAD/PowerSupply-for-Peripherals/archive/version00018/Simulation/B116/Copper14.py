from pathlib import Path
import sys,csv,os,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(os.environ['USERPROFILE'])/'OneDrive/Documents/KiCad/10.0/plugins/com.github.drewsum.kipi'))
from kipi.dc.solver import *
from kipi.sources.kicad_pcb.reader import read_board
snap=read_board(Path(sys.argv[1]).resolve())
print(snap.stackup)
with open(here/'Results/KiPI.csv','w',newline='')as out:
 w=csv.writer(out);w.writerow(['Net','Load','A','drop_mV_20C','max_via_A','max_J_A_mm2','warnings'])
 for n,src,loads in [('V5','L2',{'U6':1.5,'U11':1.5}),('P5','U6 U11',{'U12':3}),('OUT3','U12',{'J3':3}),('V3V3','L3',{'U7':1.5,'U16':1.5}),('P33','U7 U16',{'U17':3}),('OUT8','U17',{'J8':3}),('V12','L1',{'U5':2.5,'U10':2.5}),('P12','U5 U10',{'F2':5}),('SEQ12','F2',{'U15':5}),('START12','U15',{'Q5':5}),('RAMP12','Q5',{'L9':5}),('OUT2','L9',{'J2':5}),('VLEG','L4',{'U14':2}),('PLEG','U14',{'U18':.5,'U19':.5,'U20':.5,'U21':.5}),*(('LIMOUT'+str(j),'U'+str(j+14),{'L'+str(j+1):.5}) for j in range(4,8)),*(('OUT'+str(j),'L'+str(j+1),{'J'+str(j):.5})for j in range(4,8)),('BUS24','U4',{'F9':2.65,'F10':.69,'F11':.47,'F12':.46}),('GND','J1',{'J2':-5,'J3':-3,'J4':-.5,'J5':-.5,'J6':-.5,'J7':-.5,'J8':-3,'U1':2.49,'U2':2.3625,'U3':2.577,'U13':1.575})]:
  n='/'+n
  def ids(r):return [p.id for p in pads_for(snap,n,r,['9'] if n=='/GND' and r.startswith('U') else None)]
  prob=NetProblem(n,[VoltageSource(r,ids(r),1.)for r in src.split()],[CurrentLoad(r,ids(r),i)for r,i in loads.items()])
  res=run(snap,prob)
  for r,i in loads.items():
   drop=1000*(1-np.mean([res.solution.node_v[next(iter(res.mesh.pad_nodes[j].values()))[0]]for j in ids(r)]))
   row=[n,r,i,round(float(drop),4),round(res.fields.summary['via_current_max'],4),round(float(np.nanmax(res.fields.j_density)),3),' '.join(res.solution.warnings)]
   w.writerow(row);out.flush();print(row,flush=True)



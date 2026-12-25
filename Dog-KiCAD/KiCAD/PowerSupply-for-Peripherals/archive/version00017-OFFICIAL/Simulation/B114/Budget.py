"""B1.14 engineering limits, not measured values. Run after the copper simulation."""
from pathlib import Path
import csv
p=Path(__file__).parent/'Results'
runs=[float(t.split()[-1]) for t in (p/'Copper-results.txt').read_text().splitlines() if t.startswith('mV 20C')]
assert len(runs)==2
hot=1+.00393*(80-20)
assert max(runs)*hot<7
assert 2*.10*17.24/2.08*hot<2.5
def raw(s):return (.600+s*.009)*(1+7.5*((1+s*.001)/(1-s*.001))**2)
with (p/'Power-budget.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['Condition','Raw V','PC pair A','J3 A','U6/U11 pair mOhm separately','PCB effective mOhm','U12 mOhm','Wire pair mOhm','All contacts and joints mOhm','Branch mOhm','Branch drop mV','Additional error mV','CN2 V','Target met'])
 for case,s,pair,board,u,wire,contacts,err in [('Model at 80 C with allocated component losses',-1,22.5,max(runs)*hot,5.5,2.5,4,-30),('Allocated hot limits',-1,22.5,7,5.5,2.5,4,-30),('Acceptance boundary',-1,22.5,7,5.5,2.5,5,-30),('High no load',1,0,0,0,0,0,30),('Example failing contacts',-1,22.5,7,5.5,2.5,10,-30)]:
  a,j=(0,0) if s==1 else (3,3)
  r=board+u+wire+contacts
  v=raw(s)-(a*pair+j*r-err)/1000
  ok=r<=20 and 4.75<=v<=5.25
  assert ok==('failing' not in case)
  w.writerow([case,round(raw(s),6),a,j,pair,round(board,4),u,wire,contacts,round(r,4),round(j*r,4),err,round(v,6),ok])




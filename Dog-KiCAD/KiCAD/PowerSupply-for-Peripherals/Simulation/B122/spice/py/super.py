"""Sweep deck 18: ramps, held inputs, dips. Writes decks/supervised.csv"""
import subprocess,sys,json,csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).resolve().parent;D=H.parent/'decks';J=[]
for p in('4.2','19'):
    for tr in('1m','30m','0.3','1','3','10'):
        t=float(tr[:-1])*1e-3 if tr[-1]=='m' else float(tr);J.append((f'ramp 0 to 24 V in {tr}',f'tr={tr} pgfv={p} tdip={t+2.0:g} tend={t+3:g}'))
    for vh in(5,8,10,12,15,18,19.5):
        for th in(.1,1):
            for tr2 in('1m','0.3'):
                t=.01+th+(.001 if tr2=='1m' else .3);J.append((f'held at {vh} V for {th:g} s, then 24 V in {tr2}',f'vh={vh} thold={th} tr2={tr2} pgfv={p} tdip={t+2:g} tend={t+3:g}'))
    for vd in(0,5,10,15,18,20):
        for td in('0.3m','1m','3m','10m','30m','100m','300m'):
            for pw in(('10',) if p=='19' else('10','40')):J.append((f'dip to {vd} V for {td}, {pw} W',f'vd={vd} td={td} pw={pw} pgfv={p}'))
J.append(('CONTROL: fan rail overloaded, must latch 12V only','rl2=1.5'));J.append(('CONTROL: J8 overloaded, must latch J8 only','rl8=0.08'))
SH=int(sys.argv[1]) if len(sys.argv)>1 else 0;NS=int(sys.argv[2]) if len(sys.argv)>2 else 1;J=J[SH::NS]
def go(j):
    try:
        p=subprocess.run([sys.executable,str(H/'run.py'),str(D/'18_supervised_start.cir'),*j[1].split()],capture_output=True,text=True,timeout=60);r=json.loads(p.stdout.splitlines()[0])
        x=r['res'];ok='OK' if x['j8_end']>3.2 and x['out2_end']>11.4 else 'LATCHED'+(' J8' if x['j8_end']<3.2 else '')+(' 12V' if x['out2_end']<11.4 else '')
        return j,ok,x
    except subprocess.TimeoutExpired:return j,'TIMEOUT',{}
    except Exception as e:return j,'FAILED '+repr(e)[:60],{}
rows=[]
with ThreadPoolExecutor(3) as ex:
    for j,ok,x in ex.map(go,J):rows.append([*j,ok,x.get('j8_end',''),x.get('out2_end',''),x.get('delay_end','')])
with open(D/('supervised%s.csv'%('_%d'%SH if NS>1 else '')),'w',newline='') as f:w=csv.writer(f);w.writerow(['case','parameters','result','J8_V','OUT2_V','DELAY_V']);w.writerows(rows)
from collections import Counter
print(Counter((('pgood floats below 19 V' if 'pgfv=19' in r[1] else 'pgood per data sheet'),r[2]) for r in rows))
for r in rows:
    if r[2]!='OK':print(r)

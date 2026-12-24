import ctypes as ct,os
from pathlib import Path
dir=Path('C:/Program Files/KiCad/10.0/bin')
dl=os.add_dll_directory(str(dir))
lib=ct.CDLL(str(dir/'ngspice.dll'))
cb=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p)
@cb
def log(a,b,c):
 if b'Error' in a or b'stderr' in a:print(a.decode())
 return 0
lib.ngSpice_Init(log,None,None,None,None,None,None)
def cmd(s):return lib.ngSpice_Command(s.encode())
cmd('set nomoremode')
cmd('set wr_singlescale')
cmd('set wr_vecnames')
def run(case,rise,rail,peak=0,manual=False):
 end=rise+.008;tr=rise+.003
 model=f"""B1.12 supervisor test
V1 pre 0 PWL(0 0 {rise} 24)
R43 pre aux 2200
D26 0 aux DZ
.model DZ D(BV=12 IBV=3m RS=10)
C54 aux 0 100n
Biq aux 0 I=1.5m*min(V(aux)/3,1)
R44 aux ref 4700
Bref ref 0 I=max(0,(V(ref)-2.5)*1)
R45 off fbk 22k
R46 ref fbk 68k
R47 aux arm 100k
R48 arm 0 11k
C55 arm 0 10n
R49 ref off 10k
R50 ref stop 1k
D27 stop off DLED
.model DLED D(IS=1e-18 N=2)
Rint pre off 3meg
Coff off 0 80p
Bcond flag 0 V=(V(aux)<4.5) ? 1 : max(max(V(s12)-V(ref),V(s5)-V(ref)),max(V(s33)-V(ref),V(arm)-V(fbk)))
Rdel flag ctl 1k
Cdel ctl 0 750p
Soff off 0 ctl 0 SWC
.model SWC SW(Ron=100 Roff=100meg Vt=0 Vh=0.002)
"""
 if manual:model+=f"Voff key 0 pulse(0 1 {tr} 1n 1n .0002 .1)\nSkey off 0 key 0 SWC\n"
 for sig,v,rv in [('s12',12.06,44200),('s5',5.1,12400),('s33',3.384,4750)]:
  model+=f"V{sig} raw{sig} 0 PWL(0 0 {rise} 0 {rise+.001} {v} {tr} {v} {tr+.0001} {peak if sig==rail else v} {tr+.0003} {v})\nR{sig} raw{sig} {sig} {rv}\nRb{sig} {sig} 0 10k\nC{sig} {sig} 0 1n\n"
 Path(__file__).with_name(case.replace(' ','-')+'.cir').write_text(model+'.end\n')
 Path('sup112.cir').write_text(model+'.end\n')
 cmd('source sup112.cir')
 cmd(f'tran 1u {end} {rise+.0015} 2u')
 cmd('wrdata test112.dat v(off) v(ref) v(aux) v(arm) v(fbk) v(raws12) v(raws5) v(raws33)')
 cmd('destroy all')
 data=[[float(x) for x in l.split()] for l in Path('test112.dat').read_text().splitlines()[1:]]
 lo=min(x[1] for x in data if x[0]<tr)
 last=data[-1][1]
 trip=next((x for x in data if x[0]>tr and x[1]<.8),None)
 print(case,round(lo,3),round(last,3),round(trip[{'s12':6,'s5':7,'s33':8}[rail]],3) if trip and rail else '-')
 assert lo>2 and (last<.8 if manual or rail else last>2)
for r in [.0001,.01,.1]:run('startup '+str(r),r,None)
for rail,val in [('s12',15),('s5',6.5),('s33',4.3)]:run(rail,.001,rail,val)
run('OFF',.001,None,manual=True)






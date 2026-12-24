"""Illustrative closed-loop averaged LC response. The controller is a surrogate, not D-CAP3."""
import csv,sys,tempfile,subprocess
import numpy as np
out=__import__('pathlib').Path(__file__).resolve().parent/'Results'
if len(sys.argv)>1:
 import ctypes as ct,os
 from pathlib import Path
 dir=Path('C:/Program Files/KiCad/10.0/bin')
 dl=os.add_dll_directory(str(dir))
 lib=ct.CDLL(str(dir/'ngspice.dll'))
 cb=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p)
 @cb
 def log(a,b,c):
  if b'stderr' in a or b'Error' in a:print(a.decode(errors='replace'))
  return 0
 lib.ngSpice_Init(log,None,None,None,None,None,None)
 def cmd(s):return lib.ngSpice_Command(s.encode())
 cmd('set nomoremode')
 cmd('set wr_singlescale')
 cmd('set wr_vecnames')
 os.environ['PATH']=str(dir)+os.pathsep+os.environ['PATH']
 for cm in (dir.parent/'lib/ngspice').glob('*.cm'):
  buf=ct.create_unicode_buffer(1024)
  ct.windll.kernel32.GetShortPathNameW(str(cm),buf,1024)
  cmd('codemodel '+buf.value.replace(chr(92),'/'))
 cmd('set ngbehavior=psa')
 cmd('set noaskquit')
 cmd('source test.cir')
 cmd('run')
 cmd('wrdata trace.txt v(raw) v(remote) i(Lbuck)')
 sys.exit()
with (out/'Dynamic.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['rail','assumed_BW_kHz','effective_C_uF','profile','min_remote','max_remote','steady_remote','max_L_A'])
 for u,v,i,l,c,r in [('U1',12.06,5,6.8,88,.057),('U2',5.10,3,3.3,88,.039433),('U3',3.384,3,2.2,88,.036),('U13',5.1,2,3.3,88,.11675)]:
  for bw in (10,30,60):
   for cf in (.3,.6):
    for mode in (['step','boot'] if u=='U2' else ['step']):
     # State feedback places the ideal second-order poles at assumed bandwidth, damping 0.8.
     # Sample/driver lag ~1 us. Capacitor current sensing is idealized.
     L=l*1e-6;C=c*cf*1e-6;bank={'U1':44,'U2':400,'U3':500,'U13':300}[u];om=bw*2000*np.pi
     profile=f'0 0 200u 0 210u {i} 700u {i} 710u 0 1m 0' if mode=='step' else '0 0 100u 0 120u 1.6 200u 1.6 205u 2 300u 2 310u 3 400u 3 405u 1.6 700u 1.6 710u 2.6 850u 2.6 860u 1.6'
     deck=f"""B1.18 {u} averaged surrogate
Bdrv drv 0 V=min(24,max(0,v(raw)+{om*om*L*C}*({v}-v(raw))-{1.6*om*L}*(i(Lbuck)-i(Vload))))
Rdelay drv ctl 1k
Cdelay ctl 0 1n ic={v}
Epower sw 0 ctl 0 1
Lbuck sw raw {l}u ic=0
Resr raw cap 0.004
Cbank cap 0 {c*cf}u ic={v}
Vload raw intermediate 0
Rpath intermediate intermediate2 {r if u!='U13' else .045}
Resrb jack aux 0.006
Cout aux 0 {bank*cf}u ic={v}
L9 intermediate2 jack {1 if u=='U1' else 0.001}u
Rharness jack line {0.017 if u=='U1' else .07175 if u=='U13' else 0.0001}
Lbranch line board {1.175 if u=='U13' else .003}u
Lline board remote .15u
Rbulk board bulk {.116 if u=='U1' else .015}
Clegs board 0 {88*cf if u=="U13" else .001}u ic={v}
Cbulk bulk 0 {dict(U1=1344,U2=2400,U3=3600,U13=704)[u]}u ic={v}
Iload remote 0 PWL({profile})
Rbleed raw 0 10k
.options method=gear reltol=0.0001
.tran 0.2u 1m uic
.end
"""
     name=f'{u}-{mode}-{bw}-{cf}'
     (out/(name+'.cir')).write_text(deck)
     with tempfile.TemporaryDirectory()as tmp:
      t=out.__class__(tmp)
      (t/'test.cir').write_text(deck)
      run=subprocess.run([sys.executable,str(__file__),name],cwd=tmp,capture_output=True,timeout=30)
      if not (t/'trace.txt').exists():raise RuntimeError(run.stdout[:500]+run.stdout[-300:]+run.stderr[:200])
      a=np.loadtxt(t/'trace.txt',skiprows=1);assert a[-1,0]>=.000999
      time,raw,end,current=a.T
      w.writerow([u,bw,round(c*cf,1),mode,round(end.min(),4),round(end.max(),4),round(end[np.searchsorted(time,.00065)],4),round(current.max(),3)])
      if bw==30 and cf==.6:np.savetxt(out/(name+'.csv'),a[::5],delimiter=',',header='seconds,raw_V,remote_V,I_L_A',fmt='%.7g')


